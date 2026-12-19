"""JAHS-Bench-201 surrogate tasks as Optuna problems.

Imported lazily by run.py. Needs the conda-jahs env (Python 3.10, xgboost 1.5.x),
see README. Target: valid-acc after 200 epochs, higher is better. The surrogate
is deterministic. Only the valid-acc model is loaded.

Loader fix: JAHS ships its xgboost models as pickles that also store the GPU
training settings (tree_method=gpu_hist). A CPU-only xgboost cannot rebuild
them (automl/jahs_bench_201 issue #6). As the xgboost maintainers advise
(dmlc/xgboost issue #8615), the patched unpickler loads only the "Model" block
(trees, base_score, objective) and skips the training settings. It keeps the
saved nthread.
"""

from __future__ import annotations

import functools
import json
import os

DEFAULT_DATA = "/Users/chayanroychoudhury/.cache/qmc_tpe/jahs_data"
TASKS = ("cifar10", "colorectal_histology", "fashion_mnist")
TARGET = "valid-acc"
NEPOCHS = 200

_HEAD = b'{"Config":'
_SEP = b',"Model":'


def data_path():
    return os.path.abspath(os.environ.get("JAHS_DATA", DEFAULT_DATA))


def _install_loader_patch():
    import ctypes

    import xgboost
    from xgboost import core

    if getattr(xgboost.Booster.__setstate__, "_jahs_patch", False):
        return
    orig = xgboost.Booster.__setstate__

    def setstate(self, state):
        handle = state.get("handle")
        raw = bytes(handle) if handle is not None else b""
        if not raw.startswith(_HEAD):
            return orig(self, state)
        cut = raw.find(_SEP)
        cfg = json.loads(raw[len(_HEAD):cut])["learner"]
        tp = cfg["gradient_booster"]["gbtree_train_param"]
        if "gpu" not in tp["updater"] + tp["tree_method"]:
            return orig(self, state)
        if not raw.endswith(b"}"):
            raise ValueError("unexpected JAHS model layout")
        h = ctypes.c_void_p()
        core._check_call(core._LIB.XGBoosterCreate(
            core.c_array(ctypes.c_void_p, []), core.c_bst_ulong(0), ctypes.byref(h)))
        rest = {k: v for k, v in state.items() if k != "handle"}
        self.__dict__.update(rest)
        self.handle = h
        self.load_model(bytearray(raw[cut + len(_SEP):-1]))
        self.__dict__.update(rest)  # pickled fields win over attrs set by load_model
        self.set_param({"nthread": int(cfg["generic_param"]["nthread"])})

    setstate._jahs_patch = True
    xgboost.Booster.__setstate__ = setstate


@functools.lru_cache(maxsize=None)
def get_surrogate(task):
    from pathlib import Path

    _install_loader_patch()
    from jahs_bench.surrogate.model import XGBSurrogate

    return XGBSurrogate.load(Path(data_path()) / "assembled_surrogates" / task / TARGET)


class JahsProblem:
    def __init__(self, task):
        import optuna
        from jahs_bench.lib.core.configspace import joint_config_space
        from optuna.distributions import CategoricalDistribution, FloatDistribution

        if task not in TASKS:
            raise ValueError(f"unknown JAHS task {task}; choose from {TASKS}")
        self.task = task
        self.maximize = True
        self.surrogate = get_surrogate(task)
        space, self.constants = {}, {}
        for hp in joint_config_space.get_hyperparameters():
            kind = type(hp).__name__
            if kind == "UniformFloatHyperparameter":
                space[hp.name] = FloatDistribution(hp.lower, hp.upper, log=bool(hp.log))
            elif kind == "OrdinalHyperparameter":  # given to the sampler as plain choices
                space[hp.name] = CategoricalDistribution(list(hp.sequence))
            elif kind == "CategoricalHyperparameter" and len(hp.choices) > 1:
                space[hp.name] = CategoricalDistribution(list(hp.choices))
            elif kind == "CategoricalHyperparameter":
                self.constants[hp.name] = hp.choices[0]
            else:
                raise ValueError(f"unsupported hyperparameter {hp}")
        self.search_space = space
        self.directions = [optuna.study.StudyDirection.MAXIMIZE]

    def evaluate(self, params):
        return self.evaluate_batch([params])[0]

    def evaluate_batch(self, params_list):
        import pandas as pd

        # Object columns, as jahs_bench builds its own one-config query; typed
        # columns break the fashion_mnist one-hot encoder.
        df = pd.DataFrame([{**p, **self.constants} for p in params_list], dtype=object)
        df["epoch"] = NEPOCHS
        return [float(v) for v in self.surrogate.predict(df)[TARGET]]

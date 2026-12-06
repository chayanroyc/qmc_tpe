"""YAHPO Gym surrogate benchmarks as Optuna problems (lcbench, rbv2_*).

Imported lazily by run.py. Needs yahpo_gym (Python 3.11 env, see README).
"""

from __future__ import annotations

import functools
import os

DEFAULT_DATA = "/Users/chayanroychoudhury/.cache/qmc_tpe/yahpo_data"

# scenario -> (target, maximize)
SCENARIOS = {
    "lcbench": ("val_accuracy", True),
    "rbv2_aknn": ("acc", True),
}


def data_path():
    return os.path.abspath(os.environ.get("YAHPO_DATA", DEFAULT_DATA))


@functools.lru_cache(maxsize=None)
def _config_once():
    from yahpo_gym import local_config

    local_config.init_config()
    local_config.set_data_path(data_path())
    return True


@functools.lru_cache(maxsize=None)
def get_benchmark(scenario, instance):
    _config_once()
    from yahpo_gym import BenchmarkSet

    return BenchmarkSet(scenario, instance=str(instance), noisy=False)


def list_instances(scenario):
    _config_once()
    from yahpo_gym import BenchmarkSet

    return [str(i) for i in BenchmarkSet(scenario, noisy=False).instances]


def instance_param(scenario, instance):
    return get_benchmark(scenario, instance).config.config["instance_names"]


class YahpoProblem:
    def __init__(self, scenario, instance, target=None, maximize=None):
        import optuna
        from ConfigSpace import (
            CategoricalHyperparameter,
            Constant,
            UniformFloatHyperparameter,
            UniformIntegerHyperparameter,
        )
        from optuna.distributions import (
            CategoricalDistribution,
            FloatDistribution,
            IntDistribution,
        )

        dt, dm = SCENARIOS.get(scenario, (None, None))
        self.target = target or dt
        self.maximize = dm if maximize is None else maximize
        if self.target is None or self.maximize is None:
            raise ValueError(f"unknown scenario {scenario}: pass target and maximize")
        self.scenario, self.instance = scenario, str(instance)
        self.bench = get_benchmark(scenario, self.instance)
        cs = self.bench.get_opt_space(drop_fidelity_params=True)
        if cs.get_conditions() or cs.get_forbiddens():
            raise ValueError(f"{scenario}: conditions or forbidden clauses not supported")
        fid = self.bench.get_fidelity_space().get_hyperparameters()
        self.fidelity = {f.name: f.upper for f in fid}
        inst_name = instance_param(scenario, self.instance)
        self.constants = {}
        space = {}
        for hp in cs.get_hyperparameters():
            if hp.name in self.fidelity:
                continue
            if hp.name == inst_name:
                self.constants[hp.name] = hp.value if isinstance(hp, Constant) else self.instance
            elif isinstance(hp, Constant):
                self.constants[hp.name] = hp.value
            elif isinstance(hp, UniformFloatHyperparameter):
                space[hp.name] = FloatDistribution(hp.lower, hp.upper, log=bool(hp.log))
            elif isinstance(hp, UniformIntegerHyperparameter):
                space[hp.name] = IntDistribution(int(hp.lower), int(hp.upper), log=bool(hp.log))
            elif isinstance(hp, CategoricalHyperparameter):
                space[hp.name] = CategoricalDistribution(list(hp.choices))
            else:
                raise ValueError(f"unsupported hyperparameter {hp}")
        self.search_space = space
        self.directions = [
            optuna.study.StudyDirection.MAXIMIZE if self.maximize
            else optuna.study.StudyDirection.MINIMIZE
        ]

    def _full(self, params):
        cfg = dict(params)
        cfg.update(self.constants)
        cfg.update(self.fidelity)
        return cfg

    def evaluate(self, params):
        return self.evaluate_batch([params])[0]

    def evaluate_batch(self, params_list):
        out = self.bench.objective_function([self._full(p) for p in params_list])
        return [float(r[self.target]) for r in out]

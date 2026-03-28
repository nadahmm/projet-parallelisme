import threading
import time
import random
from collections import deque

# =========================
# Exceptions
# =========================

class TaskSystemError(Exception):
    pass

class ValidationError(TaskSystemError):
    pass

class DeterminismError(TaskSystemError):
    pass

# =========================
# Task
# =========================

class Task:
    def __init__(self, name, reads=None, writes=None, run=None):
        self.name = name
        self.reads = reads or []
        self.writes = writes or []
        self.run = run

# =========================
# TaskSystem
# =========================

class TaskSystem:

    def __init__(self, tasks, precedence):
        self.tasks_list = tasks
        self.precedence = precedence

        self.tasks = {t.name: t for t in tasks}
        self.task_names = list(self.tasks.keys())

        self._validate_inputs()

        # graphe initial
        self.dependencies = {
            name: set(precedence.get(name, []))
            for name in self.task_names
        }

    # =========================
    # Validation
    # =========================

    def _validate_inputs(self):
        if not isinstance(self.tasks_list, list):
            raise ValidationError("tasks doit être une liste")

        if not isinstance(self.precedence, dict):
            raise ValidationError("precedence doit être un dict")

        names = set()

        for task in self.tasks_list:
            if not isinstance(task, Task):
                raise ValidationError("élément invalide")

            if task.name in names:
                raise ValidationError("noms dupliqués")

            names.add(task.name)

            if not callable(task.run):
                raise ValidationError(f"{task.name} doit avoir une fonction run")

        # vérifier dépendances
        for t, deps in self.precedence.items():
            for d in deps:
                if d not in names:
                    raise ValidationError(f"{t} dépend de {d} inconnu")

    # =========================
    # Topological order
    # =========================

    def _topological_order(self):
        indegree = {t: len(self.dependencies[t]) for t in self.task_names}

        queue = deque([t for t in self.task_names if indegree[t] == 0])
        order = []

        while queue:
            current = queue.popleft()
            order.append(current)

            for t in self.task_names:
                if current in self.dependencies[t]:
                    indegree[t] -= 1
                    if indegree[t] == 0:
                        queue.append(t)

        if len(order) != len(self.task_names):
            raise TaskSystemError("Cycle détecté")

        return order

    # =========================
    # Exécution séquentielle
    # =========================

    def runSeq(self):
        print("Exécution séquentielle :")
        order = self._topological_order()

        for name in order:
            print(f"-> {name}")
            self.tasks[name].run()

    # =========================
    # Exécution parallèle
    # =========================

    def run(self):
        print("Exécution parallèle :")

        done_events = {
            name: threading.Event()
            for name in self.task_names
        }

        def worker(name):
            # attendre dépendances
            for dep in self.dependencies[name]:
                done_events[dep].wait()

            print(f"-> {name}")
            self.tasks[name].run()

            done_events[name].set()

        threads = []

        for name in self.task_names:
            t = threading.Thread(target=worker, args=(name,))
            t.start()
            threads.append(t)

        for t in threads:
            t.join()

    # =========================
    # Afficher dépendances
    # =========================

    def getDependencies(self, name):
        return list(self.dependencies.get(name, []))

    # =========================
    # Test déterminisme
    # =========================

    def detTestRnd(self, globals_dict, trials=5):
        vars_all = set()

        for t in self.tasks_list:
            vars_all.update(t.reads)
            vars_all.update(t.writes)

        for i in range(trials):
            init = {v: random.randint(0, 10) for v in vars_all}

            r1 = self._run_once(globals_dict, init)
            r2 = self._run_once(globals_dict, init)

            if r1 != r2:
                print("NON déterministe ❌")
                return False

        print("Déterministe ✅")
        return True

    def _run_once(self, globals_dict, init):
        for k, v in init.items():
            globals_dict[k] = v

        self.run()

        return {k: globals_dict[k] for k in init}

    # =========================
    # Performance
    # =========================

    def parCost(self):
        start = time.time()
        self.runSeq()
        t1 = time.time() - start

        start = time.time()
        self.run()
        t2 = time.time() - start

        print(f"\nTemps séquentiel : {t1:.4f}s")
        print(f"Temps parallèle  : {t2:.4f}s")
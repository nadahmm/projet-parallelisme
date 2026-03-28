from SE import Task, TaskSystem

X = 0
Y = 0
Z = 0

def t1():
    global X
    X = 1
    print("X =", X)

def t2():
    global Y
    Y = 2
    print("Y =", Y)

def somme():
    global Z
    Z = X + Y
    print("Z =", Z)

T1 = Task("T1", writes=["X"], run=t1)
T2 = Task("T2", writes=["Y"], run=t2)
TS = Task("TS", reads=["X","Y"], writes=["Z"], run=somme)

system = TaskSystem(
    [T1, T2, TS],
    {
        "T1": [],
        "T2": [],
        "TS": ["T1", "T2"]
    }
)

system.runSeq()
print()
system.run()
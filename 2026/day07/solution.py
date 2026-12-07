import collections
import itertools
import sympy
from sympy import Eq, Rational


def track_dependency(s: str) -> tuple[tuple[str, str], tuple[str, str]]:

    split_s = s.split()
    point = split_s[0]
    if split_s[2] == "at":
        coords = split_s[3].split(",")
        return ((f"{point}.x", coords[0]), (f"{point}.y", coords[1]))
    elif split_s[2] == "between":
        point_a, point_b = split_s[3], split_s[5]
        x = f"([{point_a}.x]+[{point_b}.x])//2"
        y = f"([{point_a}.y]+[{point_b}.y])//2"
        return ((f"{point}.x", x), (f"{point}.y", y))
    elif split_s[3] == "from":
        coords = split_s[2].split(",")
        targetpoint = split_s[-1]
        x = f"[{targetpoint}.x]+({coords[0]})"
        y = f"[{targetpoint}.y]+({coords[1]})"
        return ((f"{point}.x", x), (f"{point}.y", y))
    else:
        print("parsing error")
        return (("", ""), ("", ""))


input = ""
with open("data.txt", "r") as file:
    input = file.read()


def part1(text: str) -> tuple[int, int]:
    lines = text.splitlines()

    known = []
    calcs = {}
    for line in lines:
        ((px, calcx), (py, calcy)) = track_dependency(line)
        calcs[px] = f"{px}={calcx}"
        calcs[py] = f"{py}={calcy}"
        if calcx.lstrip("-").isdigit():
            known.append((px, calcx))
            known.append((py, calcy))

    queue = collections.deque(known)
    allcalcs = {}
    for k in known:
        allcalcs[k[0]] = k[1]
    shovelx, shovely = None, None
    while queue:
        if shovelx and shovely:
            print(f"shovelfound: {shovelx} {shovely}")
            break
        curknown = queue.popleft()
        to_pop = []
        for k, cal in calcs.items():
            pt, calconly = cal.split("=")[0], cal.split("=")[1]
            # print(f"curknown: {curknown}")
            calt = calconly.replace(f"[{curknown[0]}]", curknown[1])
            calcs[k] = f"{pt}={calt}"
            if calt.lstrip("-").isdigit():
                allcalcs[pt] = calt
                print(f"adding {pt}")
                queue.append((pt, calt))
                if pt == "SHOVEL.x":
                    shovelx = calt
                if pt == "SHOVEL.y":
                    shovely = calt
                to_pop.append(pt)
                continue
            try:
                res = eval(calt)
                if res:
                    queue.append((pt, str(res)))
                    print(f"adding {(pt, res)}")
                    allcalcs[pt] = str(res)
                    if pt == "SHOVEL.x":
                        shovelx = str(res)
                    if pt == "SHOVEL.y":
                        shovely = str(res)
                    to_pop.append(pt)
                    continue
            except:
                pass

            calcs[k] = f"{pt}={calt}"
        for pp in to_pop:
            del calcs[pp]
    return (shovelx, shovely)


def get_equations(s: str, axs: int) -> tuple[set, list]:
    split_s = s.split()
    point = split_s[0]
    eqs = []
    names = set()
    if split_s[2] == "at":
        eqs.append(Eq(sympy.Symbol(point), int(split_s[3].split(",")[axs])))
        names.add(point)
    elif split_s[2] == "between":
        eqs.append(
            Eq(
                sympy.Symbol(point),
                Rational(1, 2) * (sympy.Symbol(split_s[3]) + sympy.Symbol(split_s[5])),
            )
        )
        names.update([point, split_s[3], split_s[5]])
    elif split_s[2:] and split_s[3] == "from":
        eqs.append(
            Eq(
                sympy.Symbol(point),
                sympy.Symbol(split_s[-1]) + int(split_s[2].split(",")[axs]),
            )
        )
        names.update([point, split_s[-1]])
    return names, eqs


input = ""
with open("data.txt", "r") as file:
    input = file.read()


def part2(text: str) -> tuple[int, int]:
    lines = text.splitlines()
    x_x, x_y = None, None
    for i in (0, 1):
        varis = set()
        eqs = []
        for line in lines:
            v, e = get_equations(line, i)
            varis.update(v)
            eqs += e
        names = sorted(varis)
        (vals,) = sympy.linsolve(eqs, [sympy.Symbol(n) for n in names])
        val_by_name = {}
        for n, values in zip(names, vals):
            val_by_name[n] = values
        if i == 0:
            x_x = val_by_name["X"]
        else:
            x_y = val_by_name["X"]
    return (x_x, x_y)


print(part2(input))

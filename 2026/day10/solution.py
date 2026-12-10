import collections

input = ""
with open("10.txt", "r") as file:
    input = file.read()


def bfs(grid, start):
    height = len(grid)
    width = len(grid[0])

    dist = {start: 0}
    queue = collections.deque([start])

    dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]

    while queue:
        y, x = queue.popleft()
        for dir_y, dir_x in dirs:
            nb_y, nb_x = y + dir_y, x + dir_x
            if not (0 <= nb_y < height and 0 <= nb_x < width):
                continue
            if grid[nb_y][nb_x] == "#":
                continue
            if (nb_y, nb_x) in dist:
                continue
            dist[(nb_y, nb_x)] = dist[(y, x)] + 1
            queue.append((nb_y, nb_x))
    return dist


def findposis(grid):

    robots = []
    stations = []
    for y, height in enumerate(grid):
        for x, char in enumerate(height):
            if char == "@":
                robots.append((y, x))
            if char == "S":
                stations.append((y, x))
    return robots, stations


def dfs(dists, robot, seen, total, best):
    n = len(dists)
    if total >= best[0]:
        return float("inf")
    if robot == n:
        best[0] = total
        return total
    res = float("inf")
    for station in range(n):
        if station in seen:
            continue
        seen.add(station)
        returnres = dfs(dists, robot + 1, seen, total + dists[robot][station], best)
        res = min(returnres, res)
        seen.remove(station)
    return res


def part1(text):
    grids = []
    lines = text.splitlines()
    grid = []
    for line in lines:
        if line == "":
            grids.append(grid)
            grid = []
        else:
            grid.append(line)
    grids.append(grid)

    res = 1
    for grid in grids:
        robotposis, stationposis = findposis(grid)
        costperrobot = []
        for robotpos in robotposis:
            dists = bfs(grid, robotpos)
            stations = []
            for stationpos in stationposis:
                stations.append(dists.get(stationpos, float("inf")))
            costperrobot.append(stations)
        best = [float("inf")]
        res *= dfs(costperrobot, 0, set(), 0, best)
    return res


def part2(text):
    grids = []
    lines = text.splitlines()
    grid = []
    for line in lines:
        if line == "":
            grids.append(grid)
            grid = []
        else:
            grid.append(line)
    grids.append(grid)

    subgrids = collections.defaultdict(list)

    for ind, grid in enumerate(grids):
        starti = 0
        for i in range(starti, len(grid[0])):
            border = True
            for j in range(len(grid)):
                if grid[j][i] == "#":
                    continue
                elif grid[j][i] != "#":
                    border = False
                    break

            if border:
                print(f"border at {i}")
                starti = i
             
    print(subgrids)


print(part2(input))

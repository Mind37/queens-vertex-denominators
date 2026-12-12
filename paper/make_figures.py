"""Figures for the queens-denominators paper. Writes figure_nine.tex (the 9-queen vertex configuration on [0,37]^2)
and figure_eleven.tex (the 11-queen one on [0,109]^2). Every attack relation drawn is first checked against the
coordinates; the script stops if one fails."""

COLORS = {'x': 'blue!75!black', 'y': 'orange!90!black', 'd': 'green!50!black', 'a': 'violet'}
FORMS = {'x': (1, 0), 'y': (0, 1), 'd': (1, -1), 'a': (1, 1)}

NINE = dict(
    N=37,
    X=[24, 0, 37, 24, 14, 14, 18, 18, 21],
    Y=[27, 23, 24, 37, 23, 37, 27, 5, 24],
    B=[('x', 0, 3), ('x', 4, 5), ('x', 6, 7), ('y', 0, 6), ('y', 1, 4), ('y', 2, 8), ('y', 3, 5),
       ('d', 0, 8), ('d', 1, 5), ('d', 2, 7), ('d', 4, 6), ('a', 0, 5), ('a', 1, 7), ('a', 2, 3), ('a', 6, 8)],
)
ELEVEN = dict(
    N=109,
    X=[0, 0, 70, 70, 27, 27, 36, 36, 38, 38, 19],
    Y=[82, 36, 34, 66, 55, 109, 34, 0, 36, 66, 55],
    B=[('x', 2, 3), ('x', 4, 5), ('x', 6, 7), ('x', 8, 9), ('y', 4, 10), ('y', 2, 6), ('y', 1, 8), ('y', 3, 9),
       ('d', 0, 5), ('d', 2, 7), ('d', 4, 9), ('d', 6, 8), ('d', 1, 10), ('a', 1, 7), ('a', 8, 10), ('a', 3, 5),
       ('a', 2, 9), ('a', 0, 4)],
)


def figure(cfg, size, path, label_shift):
    N, X, Y, B = cfg['N'], cfg['X'], cfg['Y'], cfg['B']
    s = size / N
    for t, i, j in B:
        a, b = FORMS[t]
        if a * X[i] + b * Y[i] != a * X[j] + b * Y[j]:
            raise SystemExit(f"relation {t} {i}-{j} fails")
    if len(set(zip(X, Y))) != len(X):
        raise SystemExit("two queens on one square")
    out = [r"\begin{tikzpicture}"]
    out.append(rf"\draw[gray!60, line width=0.5pt] (0,0) rectangle ({size:.3f},{size:.3f});")
    for v in (0, N):
        out.append(rf"\node[font=\scriptsize, gray] at ({v * s:.3f},-0.28) {{${v}$}};")
        out.append(rf"\node[font=\scriptsize, gray] at (-0.32,{v * s:.3f}) {{${v}$}};")
    for t, i, j in B:
        out.append(rf"\draw[{COLORS[t]}, line width=1.1pt] ({X[i] * s:.3f},{Y[i] * s:.3f}) -- "
                   rf"({X[j] * s:.3f},{Y[j] * s:.3f});")
    for q, (x, y) in enumerate(zip(X, Y)):
        out.append(rf"\fill ({x * s:.3f},{y * s:.3f}) circle (2.3pt);")
        dx, dy = label_shift.get(q, (0.22, 0.2))
        out.append(rf"\node[font=\scriptsize] at ({x * s + dx:.3f},{y * s + dy:.3f}) {{$P_{{{q}}}$}};")
    out.append(r"\end{tikzpicture}")
    open(path, "w").write("\n".join(out) + "\n")
    print(f"{path}: {len(B)} relations checked, {len(X)} queens")


figure(NINE, 6.0, "figure_nine.tex",
       {1: (-0.32, 0.0), 2: (0.0, 0.25), 3: (0.0, 0.24), 5: (-0.1, 0.24), 7: (0.3, 0.0), 4: (-0.25, -0.22), 8: (0.05, -0.27), 0: (0.3, -0.05)})
figure(ELEVEN, 6.0, "figure_eleven.tex",
       {0: (0.32, 0.0), 1: (0.32, 0.0), 5: (0.0, 0.24), 7: (0.3, 0.05), 10: (-0.32, 0.0)})

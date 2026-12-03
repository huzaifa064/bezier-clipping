
"""
BEZIER CLIPPING - POLYNOMIAL ROOT FINDER

Course: Modelling of Curves and Surfaces (1)
Academic year: 2026/2027
Programming Assignment No. 2

Run:
    py main.py

Libraries:
    Python standard library only (Tkinter, math)
"""

import math
import tkinter as tk
from tkinter import ttk, messagebox


# ============================================================
# CONSTANTS
# ============================================================

EPS_STOP = 0.0001
EPS_SPLIT = 0.000001

MAX_INTERVALS = 200000


# ============================================================
# 1. POLYNOMIAL PARSER
# ============================================================

def parse_polynomial(expression):
    """
    Converts a polynomial string into a coefficient list.

    Example:
        3t^3 + 2t^2 - 5t + 1

    Returns:
        [1, -5, 2, 3]

    Meaning:
        1 - 5t + 2t^2 + 3t^3
    """

    expression = expression.replace(" ", "")
    expression = expression.replace("*", "")

    if not expression:
        raise ValueError("Polynomial cannot be empty.")

    # Split terms while preserving their signs.
    starts = [0]

    for i in range(1, len(expression)):
        if expression[i] in "+-":
            if expression[i - 1] not in "eE":
                starts.append(i)

    starts.append(len(expression))

    terms = [
        expression[starts[i]:starts[i + 1]]
        for i in range(len(starts) - 1)
    ]

    powers = {}

    for term in terms:

        if not term:
            continue

        sign = 1.0

        if term.startswith("+"):
            term = term[1:]

        elif term.startswith("-"):
            sign = -1.0
            term = term[1:]

        if "t" not in term:

            power = 0
            coefficient = sign * float(term)

        else:

            coefficient_text, exponent_text = term.split("t")

            if coefficient_text == "":
                coefficient = 1.0
            else:
                coefficient = float(coefficient_text)

            coefficient *= sign

            if exponent_text == "":
                power = 1

            elif exponent_text.startswith("^"):

                power = int(exponent_text[1:])

                if power < 1:
                    raise ValueError(
                        "Exponent must be a positive integer."
                    )

            else:
                raise ValueError(
                    "Use ^ for powers, for example t^3."
                )

        powers[power] = (
            powers.get(power, 0.0) + coefficient
        )

    if not powers:
        raise ValueError("Invalid polynomial.")

    degree = max(powers)

    coefficients = [0.0] * (degree + 1)

    for power, coefficient in powers.items():
        coefficients[power] = coefficient

    # Remove unnecessary leading zero coefficients.
    while (
        len(coefficients) > 1
        and abs(coefficients[-1]) < 1e-15
    ):
        coefficients.pop()

    return coefficients


# ============================================================
# 2. POLYNOMIAL EVALUATION
# ============================================================

def polynomial_value(coefficients, t):
    """
    Evaluates p(t) using Horner's method.
    """

    result = 0.0

    for coefficient in reversed(coefficients):
        result = result * t + coefficient

    return result


# ============================================================
# 3. BLOSSOM / POLAR FORM
# ============================================================

def blossom(coefficients, arguments):
    """
    Calculates the blossom of a polynomial.

    The blossom of t^k is:

        e_k(t1,...,tn) / C(n,k)

    where e_k is the elementary symmetric polynomial.
    """

    degree = len(coefficients) - 1

    elementary = [0.0] * (degree + 1)

    elementary[0] = 1.0

    used = 0

    for value in arguments:

        used += 1

        for k in range(min(used, degree), 0, -1):

            elementary[k] += (
                value * elementary[k - 1]
            )

    result = 0.0

    for k, coefficient in enumerate(coefficients):

        if k == 0:
            term = 1.0

        else:
            term = (
                elementary[k] / math.comb(degree, k)
            )

        result += coefficient * term

    return result


# ============================================================
# 4. BEZIER CONTROL POINTS
# ============================================================

def bezier_control_points(coefficients, a, b):
    """
    Creates Bezier control vertices for interval [a,b].

    The x-coordinate is uniformly parametrized.

    The y-coordinate is calculated using the blossom.
    """

    degree = len(coefficients) - 1

    if degree == 0:
        return [
            (a, coefficients[0]),
            (b, coefficients[0])
        ]

    points = []

    for i in range(degree + 1):

        arguments = (
            [a] * (degree - i)
            + [b] * i
        )

        x = a + i * (b - a) / degree

        y = blossom(coefficients, arguments)

        points.append((x, y))

    return points


# ============================================================
# 5. CONVEX HULL
# ============================================================

def cross_product(origin, point_a, point_b):

    return (
        (point_a[0] - origin[0])
        * (point_b[1] - origin[1])

        -

        (point_a[1] - origin[1])
        * (point_b[0] - origin[0])
    )


def convex_hull(points):
    """
    Calculates the convex hull using
    the monotone chain algorithm.
    """

    points = sorted(set(points))

    if len(points) <= 1:
        return points

    lower = []

    for point in points:

        while (
            len(lower) >= 2
            and cross_product(
                lower[-2],
                lower[-1],
                point
            ) <= 0
        ):
            lower.pop()

        lower.append(point)

    upper = []

    for point in reversed(points):

        while (
            len(upper) >= 2
            and cross_product(
                upper[-2],
                upper[-1],
                point
            ) <= 0
        ):
            upper.pop()

        upper.append(point)

    return lower[:-1] + upper[:-1]


# ============================================================
# 6. HULL INTERSECTION WITH X-AXIS
# ============================================================

def hull_axis_intersections(hull):
    """
    Finds intersections of convex hull edges
    with the x-axis (y = 0).
    """

    if not hull:
        return []

    if len(hull) == 1:

        if abs(hull[0][1]) < 1e-14:
            return [hull[0][0]]

        return []

    intersections = []

    for i, (x1, y1) in enumerate(hull):

        x2, y2 = hull[(i + 1) % len(hull)]

        first_zero = abs(y1) < 1e-14
        second_zero = abs(y2) < 1e-14

        if first_zero:
            intersections.append(x1)

        if second_zero:
            intersections.append(x2)

        if y1 * y2 < 0:

            parameter = -y1 / (y2 - y1)

            x = x1 + parameter * (x2 - x1)

            intersections.append(x)

    return intersections


# ============================================================
# 7. MERGE CLOSE ROOTS
# ============================================================

def merge_roots(roots):
    """
    Merges consecutive root estimates
    whose distance is smaller than EPS_SPLIT.
    """

    if not roots:
        return []

    roots = sorted(roots)

    merged = [roots[0]]

    for root in roots[1:]:

        if abs(root - merged[-1]) < EPS_SPLIT:

            merged[-1] = (
                merged[-1] + root
            ) / 2.0

        else:
            merged.append(root)

    return merged


# ============================================================
# 8. BEZIER CLIPPING ALGORITHM
# ============================================================

def bezier_clipping(coefficients, initial_a, initial_b):
    """
    Finds roots using Bezier clipping.

    Algorithm:

    1. Construct Bezier control points.
    2. Calculate their convex hull.
    3. Find intersections with x-axis.
    4. Shorten the interval.
    5. Stop, continue clipping or split recursively.
    """

    if len(coefficients) == 1:

        if abs(coefficients[0]) < 1e-15:
            return [], "The zero polynomial has infinitely many roots."

        return [], "A non-zero constant polynomial has no roots."

    roots = []

    intervals = [(initial_a, initial_b)]

    visited = 0

    while intervals:

        a, b = intervals.pop()

        visited += 1

        if visited > MAX_INTERVALS:
            raise RuntimeError(
                "Maximum number of intervals reached."
            )

        if b <= a:
            continue

        # Step 1: Construct control points.
        controls = bezier_control_points(
            coefficients, a, b
        )

        # Step 2: Calculate convex hull.
        hull = convex_hull(controls)

        # Step 3: Find x-axis intersections.
        intersections = hull_axis_intersections(hull)

        if not intersections:
            continue

        # Step 4: Shorten the interval.
        new_a = max(a, min(intersections))
        new_b = min(b, max(intersections))

        if new_a > new_b:
            continue

        old_length = b - a
        new_length = new_b - new_a

        # Step 5: Check stopping condition.
        if new_length < EPS_STOP:

            root = (new_a + new_b) / 2.0

            roots.append(root)

            continue

        reduction = old_length - new_length

        if reduction > EPS_SPLIT:

            # Continue clipping.
            next_a = max(
                initial_a,
                new_a - EPS_STOP / 4.0
            )

            next_b = min(
                initial_b,
                new_b + EPS_STOP / 4.0
            )

            if next_b - next_a >= old_length - EPS_SPLIT:

                midpoint = (a + b) / 2.0

                intervals.append((a, midpoint))

                intervals.append((
                    midpoint + EPS_STOP / 2.0,
                    b
                ))

            else:

                intervals.append((next_a, next_b))

        else:

            # Split the interval into two parts.
            midpoint = (a + b) / 2.0

            intervals.append((a, midpoint))

            intervals.append((
                midpoint + EPS_STOP / 2.0,
                b
            ))

    return merge_roots(roots), None


# ============================================================
# 9. DE CASTELJAU ALGORITHM
# ============================================================

def de_casteljau(points, u):
    """
    Evaluates a Bezier curve at parameter u.
    Used for drawing the polynomial graph.
    """

    work = [list(point) for point in points]

    while len(work) > 1:

        work = [

            [
                (1 - u) * work[i][0]
                + u * work[i + 1][0],

                (1 - u) * work[i][1]
                + u * work[i + 1][1]
            ]

            for i in range(len(work) - 1)
        ]

    return work[0]


# ============================================================
# 10. GRAPHICAL USER INTERFACE
# ============================================================

class BezierClippingApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Bezier Clipping - Polynomial Root Finder"
        )

        self.root.geometry("1050x720")

        self.root.minsize(820, 580)

        self.polynomial = tk.StringVar(
            value=(
                "t - 0.16667t^3 + "
                "0.00833t^5 - 0.00019t^7"
            )
        )

        self.a = tk.StringVar(value="-3.5")

        self.b = tk.StringVar(value="3.5")

        self.status = tk.StringVar(
            value="Enter a polynomial and click Find Roots."
        )

        self.coefficients = None

        self.interval = None

        self.roots = []

        self.create_interface()

    # --------------------------------------------------------
    # Create interface
    # --------------------------------------------------------

    def create_interface(self):

        main = ttk.Frame(
            self.root,
            padding=12
        )

        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            main,
            text="Bezier Clipping - Polynomial Root Finder",
            font=("Segoe UI", 17, "bold")
        ).pack(anchor=tk.W, pady=(0, 10))

        # Input section.
        input_box = ttk.LabelFrame(
            main,
            text="Input Parameters",
            padding=10
        )

        input_box.pack(fill=tk.X, pady=5)

        ttk.Label(
            input_box,
            text="Polynomial p(t):"
        ).grid(row=0, column=0, padx=5)

        ttk.Entry(
            input_box,
            textvariable=self.polynomial,
            font=("Consolas", 11)
        ).grid(
            row=0,
            column=1,
            columnspan=5,
            sticky=tk.EW,
            padx=5,
            pady=5
        )

        ttk.Label(
            input_box,
            text="Interval a:"
        ).grid(row=1, column=0, padx=5)

        ttk.Entry(
            input_box,
            textvariable=self.a,
            width=12
        ).grid(row=1, column=1)

        ttk.Label(
            input_box,
            text="b:"
        ).grid(row=1, column=2, padx=5)

        ttk.Entry(
            input_box,
            textvariable=self.b,
            width=12
        ).grid(row=1, column=3)

        ttk.Button(
            input_box,
            text="Find Roots",
            command=self.calculate
        ).grid(row=1, column=4, padx=5)

        ttk.Button(
            input_box,
            text="Clear",
            command=self.clear
        ).grid(row=1, column=5, padx=5)

        ttk.Label(
            input_box,
            text="Examples:"
        ).grid(row=2, column=0, padx=5, pady=5)

        ttk.Button(
            input_box,
            text="Load sin_7",
            command=self.load_sine
        ).grid(row=2, column=1)

        ttk.Button(
            input_box,
            text="Load cos_8",
            command=self.load_cosine
        ).grid(row=2, column=2)

        input_box.columnconfigure(1, weight=1)

        # Graph section.
        graph_box = ttk.LabelFrame(
            main,
            text="Polynomial Graph",
            padding=6
        )

        graph_box.pack(
            fill=tk.BOTH,
            expand=True
        )

        self.canvas = tk.Canvas(
            graph_box,
            bg="white",
            highlightthickness=1,
            highlightbackground="#999999"
        )

        self.canvas.pack(
            fill=tk.BOTH,
            expand=True
        )

        self.canvas.bind(
            "<Configure>",
            self.redraw
        )

        # Results section.
        result_box = ttk.LabelFrame(
            main,
            text="Calculated Roots",
            padding=8
        )

        result_box.pack(fill=tk.X, pady=8)

        self.output = tk.Text(
            result_box,
            height=3,
            font=("Consolas", 10)
        )

        self.output.pack(fill=tk.X)

        self.output.insert(
            tk.END,
            "Roots will appear here."
        )

        self.output.configure(state=tk.DISABLED)

        ttk.Label(
            main,
            textvariable=self.status
        ).pack(anchor=tk.W)

    # --------------------------------------------------------
    # Display results
    # --------------------------------------------------------

    def set_output(self, text):

        self.output.configure(state=tk.NORMAL)

        self.output.delete("1.0", tk.END)

        self.output.insert(tk.END, text)

        self.output.configure(state=tk.DISABLED)

    # --------------------------------------------------------
    # Sample polynomials
    # --------------------------------------------------------

    def load_sine(self):

        self.polynomial.set(
            "t - 0.16667t^3 + "
            "0.00833t^5 - 0.00019t^7"
        )

        self.a.set("-3.5")

        self.b.set("3.5")

        self.status.set("Loaded sin_7 example.")

    def load_cosine(self):

        self.polynomial.set(
            "1 - 0.5t^2 + "
            "0.04166t^4 - 0.00138t^6 "
            "+ 0.00002t^8"
        )

        self.a.set("-5.0")

        self.b.set("5.0")

        self.status.set("Loaded cos_8 example.")

    # --------------------------------------------------------
    # Calculate roots
    # --------------------------------------------------------

    def calculate(self):

        try:

            coefficients = parse_polynomial(
                self.polynomial.get()
            )

            a = float(self.a.get())

            b = float(self.b.get())

            if (
                not math.isfinite(a)
                or not math.isfinite(b)
                or a >= b
            ):
                raise ValueError(
                    "Enter a valid interval where a < b."
                )

            roots, message = bezier_clipping(
                coefficients, a, b
            )

            self.coefficients = coefficients

            self.interval = (a, b)

            self.roots = roots

            if message:

                result = message

            elif roots:

                result = "\n".join(
                    f"Root {i + 1}: {root:.10f}"
                    for i, root in enumerate(roots)
                )

            else:

                result = (
                    "No roots found in the given interval."
                )

            self.set_output(result)

            self.status.set(
                f"Degree: {len(coefficients)-1} | "
                f"Interval: [{a:g}, {b:g}] | "
                f"Roots: {len(roots)}"
            )

            self.draw_graph()

        except (ValueError, OverflowError) as error:

            messagebox.showerror(
                "Input Error",
                str(error)
            )

        except RuntimeError as error:

            messagebox.showerror(
                "Calculation Warning",
                str(error)
            )

    # --------------------------------------------------------
    # Clear graph
    # --------------------------------------------------------

    def clear(self):

        self.canvas.delete("all")

        self.coefficients = None

        self.interval = None

        self.roots = []

        self.set_output("Roots will appear here.")

        self.status.set("Graph cleared.")

    # --------------------------------------------------------
    # Redraw graph after resizing
    # --------------------------------------------------------

    def redraw(self, event=None):

        if self.coefficients is not None:

            self.draw_graph()

    # --------------------------------------------------------
    # Draw graph and highlight roots
    # --------------------------------------------------------

    def draw_graph(self):

        if self.coefficients is None:
            return

        self.canvas.delete("all")

        width = max(
            self.canvas.winfo_width(),
            300
        )

        height = max(
            self.canvas.winfo_height(),
            250
        )

        left = 60

        right = 22

        top = 24

        bottom = 42

        plot_width = width - left - right

        plot_height = height - top - bottom

        a, b = self.interval

        controls = bezier_control_points(
            self.coefficients,
            a,
            b
        )

        # Sample the Bezier curve.
        samples = [

            de_casteljau(
                controls,
                i / 700
            )

            for i in range(701)
        ]

        y_values = [
            point[1] for point in samples
        ] + [0.0]

        y_min = min(y_values)

        y_max = max(y_values)

        if abs(y_max - y_min) < 1e-12:

            y_min -= 1

            y_max += 1

        else:

            padding = (
                (y_max - y_min) * 0.1
            )

            y_min -= padding

            y_max += padding

        def screen_x(x):

            return (
                left
                + (x - a) / (b - a) * plot_width
            )

        def screen_y(y):

            return (
                top
                + (y_max - y)
                / (y_max - y_min)
                * plot_height
            )

        # Draw grid and labels.
        for i in range(6):

            x = left + i * plot_width / 5

            value = a + i * (b - a) / 5

            self.canvas.create_line(
                x,
                top,
                x,
                top + plot_height,
                fill="#e8e8e8"
            )

            self.canvas.create_text(
                x,
                top + plot_height + 17,
                text=f"{value:.2g}"
            )

        for i in range(5):

            y = top + i * plot_height / 4

            value = (
                y_max - i * (y_max - y_min) / 4
            )

            self.canvas.create_line(
                left,
                y,
                left + plot_width,
                y,
                fill="#e8e8e8"
            )

            self.canvas.create_text(
                left - 8,
                y,
                text=f"{value:.3g}",
                anchor=tk.E
            )

        # Draw x-axis.
        if y_min <= 0 <= y_max:

            axis_y = screen_y(0)

            self.canvas.create_line(
                left,
                axis_y,
                left + plot_width,
                axis_y,
                fill="#333333",
                width=1.5
            )

        # Draw y-axis.
        if a <= 0 <= b:

            axis_x = screen_x(0)

            self.canvas.create_line(
                axis_x,
                top,
                axis_x,
                top + plot_height,
                fill="#333333",
                width=1.5
            )

        # Draw polynomial curve.
        coordinates = []

        for x, y in samples:

            coordinates.extend([
                screen_x(x),
                screen_y(y)
            ])

        self.canvas.create_line(
            *coordinates,
            fill="#1769aa",
            width=2.5
        )

        # Highlight roots using red circles.
        for i, root in enumerate(self.roots):

            x = screen_x(root)

            y = screen_y(0)

            radius = 6

            self.canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill="#e53935",
                outline="white",
                width=1.5
            )

            self.canvas.create_text(
                x,
                y - 16,
                text=f"r{i+1}",
                fill="#c62828"
            )

        self.canvas.create_text(
            left + plot_width / 2,
            height - 8,
            text="t"
        )

        self.canvas.create_text(
            18,
            top + 8,
            text="p(t)"
        )


# ============================================================
# 11. MAIN PROGRAM
# ============================================================

def main():

    root = tk.Tk()

    BezierClippingApp(root)

    root.mainloop()


if __name__ == "__main__":

    main()

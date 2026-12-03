

# Polynomial Root Finder Using Bézier Clipping

**Course:** Modelling of Curves and Surfaces (1)  
**Academic Year:** 2026/2027  
**Programming Assignment No. 2**  
**Topic:** Bézier Clipping

## 1. Overview

This project implements a polynomial root-finding application using the **Bézier Clipping algorithm**.

The application finds real roots of a polynomial within a specified interval. It uses Bézier control points, the convex hull property, and interval clipping to narrow down possible root locations.

The graphical interface allows users to enter polynomial expressions, specify search intervals, visualize polynomial graphs, and identify the calculated roots.

## 2. Application Screenshot

![Polynomial Root Finder Application](application.png)

*The screenshot file `application.png` must be placed in the same directory as this README file.*

## 3. Features

- Polynomial input using the variable `t`.
- Custom search interval.
- Polynomial expression parsing.
- Bézier control point calculation using the blossom (polar form).
- Convex hull construction.
- Intersection detection between the convex hull and the x-axis.
- Bézier clipping to reduce the search interval.
- Interval splitting when necessary.
- Merging of nearby root estimates.
- Graph visualization with highlighted roots.
- Built-in polynomial examples.

## 4. Polynomial Input Format

The application accepts polynomial expressions using the variable `t`.

### Mathematical Examples

- $p(t) = t^3 - 2t + 1$
- $p(t) = 2t^4 + 3t^2 - 5$
- $p(t) = t^2 - 4$
- $p(t) = 5t - 7$

### Input Rules

- Spaces are ignored.
- If the coefficient is omitted, it is considered to be $1$.
- If the exponent is omitted, it is considered to be $1$.
- Terms without the variable $t$ are treated as constants.
- Exponents are written using the `^` symbol.

## 5. Provided Polynomial Examples

### Example 1: sin_7(t)

Polynomial:

$$
p(t) = t - 0.16667t^3 + 0.00833t^5 - 0.00019t^7
$$

Search interval:

$$
[a,b] = [-3.5, 3.5]
$$

### Example 2: cos_8(t)

Polynomial:

$$
p(t) = 1 - 0.5t^2 + 0.04166t^4 - 0.00138t^6 + 0.00002t^8
$$

Search interval:

$$
[a,b] = [-5,5]
$$

## 6. Bézier Clipping Algorithm

The application follows these main steps:

1. Parse the polynomial expression and determine its coefficients and degree.
2. Calculate Bézier control points using the blossom (polar form).
3. Construct the convex hull of the control points.
4. Calculate the intersections between the convex hull and the x-axis.
5. Use the intersections to reduce the current search interval.
6. Repeat the clipping process until the stopping tolerance is reached.
7. Split the interval when necessary to continue the search.
8. Merge root estimates that are sufficiently close.
9. Display the polynomial graph and highlight the detected roots.

## 7. Numerical Parameters

The algorithm uses the following tolerances:

| Parameter | Value |
|---|---:|
| $\varepsilon_{\text{stop}}$ | $0.0001$ |
| $\varepsilon_{\text{split}}$ | $0.000001$ |

These parameters control when the algorithm stops refining an interval and when nearby root estimates are merged.

## 8. Technologies Used

- **Python 3** – Main programming language.
- **Tkinter** – Graphical user interface.
- **Mathematical algorithms** – Polynomial evaluation and root finding.
- **Bézier geometry** – Control points, convex hull, and clipping.

## 9. Installation and Execution

### Requirements

- Python 3 installed on your computer.
- No additional external Python libraries are required if the implementation uses only standard-library modules.

### Run the Application

1. Download or clone this repository.
2. Open the project directory in a terminal.
3. Execute:

```bash
python main.py
```

On Windows, you can also use:

```powershell
py main.py
```

## 10. How to Use the Application

1. Start the application.
2. Enter a polynomial expression or select a built-in example.
3. Enter the lower and upper limits of the search interval.
4. Click **Find Roots**.
5. View the polynomial graph and highlighted root locations.
6. Use **Clear** to reset the application.

## 11. Project Structure

```text
bezier-clipping/
│
├── main.py
├── README.md
└── application.png
```

## 12. Author

**Huzaifa**

**Course:** Modelling of Curves and Surfaces (1)  
**Academic Year:** 2026/2027  
**Assignment:** Programming Assignment No. 2 – Bézier Clipping

---

*This project was developed as part of the coursework for Modelling of Curves and Surfaces (1).*


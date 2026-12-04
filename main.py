from bakery import assert_equal
from drafter import *
from dataclasses import dataclass
import matplotlib.pyplot as plt
import numpy as np
from scipy import optimize

set_website_title("Calculator")
set_site_information(
    author="Sanmi Olle",
    description="Complete basic equations and expand beyond it.",
    sources="Thanks to the Drafter docs and years of experience from friends and instructors",
    planning=["plan.pdf", "design.pdf", "LLM Conversation Calculator Sanmi Olle.pdf"],
    links=["https://github.com/solle-coder/solle.githum.io-respository-name"]
)

hide_debug_information()
set_website_framed(False)

set_website_style("almond")

@dataclass
class Calculation:
    expression: str
    answer: str
    category: str
    
@dataclass
class Settings:
    degree_mode:bool
    show_grid: bool
    line_color: str
    
@dataclass
class State:
    calculations: list[Calculation]
    settings: Settings
    current_page: str
    last_answer: str
    
def is_valid_number(text: str) -> bool:
    """
    Validates whether a user input string represents a valid number (integer,
    negative, or decimal) or a supported 'pi' expression before parsing.
    Prevents ValueError crashes on blank or non-numeric inputs.
    """
    cleaned = text.strip().lower().replace(" ", "")
    pi_options = ["pi", "-pi", "pi/2", "-pi/2", "pi/3", "pi/4", "pi/6", "2*pi", "2pi"]
    if cleaned in pi_options:
        return True

    if cleaned.startswith("-"):
        cleaned = cleaned[1:]
    if cleaned == "" or cleaned == ".":
        return False

    parts = cleaned.split(".")
    if len(parts) > 2:
        return False
    for part in parts:
        if part != "" and not part.isdigit():
            return False
    return True

assert_equal(is_valid_number("42"), True)
assert_equal(is_valid_number("-3.14"), True)
assert_equal(is_valid_number("pi/2"), True)
assert_equal(is_valid_number(""), False)
assert_equal(is_valid_number("abc"), False)

def parse_number(text: str) -> float:
    """
    Converts a validated input string into a standard Python float.
    Supports 'pi' expressions using NumPy's np.pi constant.
    """
    cleaned = text.strip().lower().replace(" ", "")
    if cleaned == "pi":
        return float(np.pi)
    elif cleaned == "-pi":
        return float(-np.pi)
    elif cleaned == "pi/2":
        return float(np.pi / 2)
    elif cleaned == "-pi/2":
        return float(-np.pi / 2)
    elif cleaned == "pi/3":
        return float(np.pi / 3)
    elif cleaned == "pi/4":
        return float(np.pi / 4)
    elif cleaned == "pi/6":
        return float(np.pi / 6)
    elif cleaned == "2*pi" or cleaned == "2pi":
        return float(2 * np.pi)
    return float(cleaned)

assert_equal(parse_number("3.5"), 3.5)
assert_equal(round(parse_number("pi"), 4), 3.1416)
assert_equal(round(parse_number("pi/2"), 4), 1.5708)

@route
def index(state: State) -> Page:
    """
    This creates the home page which allows you to pick the options
    of which type of calculator you would want to use. There is also
    a history page where you can view the calculations performed.
    """
    
    state.current_page = "Home"
    return Page(state, [
        Header("Scientific Calculator"),
        "Current Section: " + state.current_page + "\n",
        "Welcome to the Scientific Calculator!\n",
        "With this calculator, you can perform many different equations through basic arithmetic to plotting on a graph.\n",
        "In this calculator, you have 4 types of calculators to choose from:\n",
        
        BulletedList([
            "Arithmetic",
            "Algebra",
            "Trigonometry",
            "Graph Plotting"
        ]),
        
        "\nSelect a calculator you want to use for your experiment:\n",
        
        Button("Arithmetic Calculator", arithmetic),
        Button("Algebra Calculator", algebra),
        Button("Trigonometry Calculator", trigonometry),
        Button("Graphing Calculator", graph),
        Button("Calculation History", calculator_history)
    ])

def arithmetic_calculation(num1: float, num2: float, operation: str) -> str:
    if operation == "+":
        return str(num1 + num2)
    elif operation == "-":
        return str(num1 - num2)
    elif operation == "*":
        return str(num1 * num2)
    elif operation == "/":
        if num2 == 0:
            return "Math Error: Cannot divide by zero!"
        return str(num1 / num2)
    elif operation == "^":
        return str(float(np.power(num1, num2)))
    return "Invalid Operation"
    
assert_equal(arithmetic_calculation(2.0, 3.5, "+"), "5.5")
assert_equal(arithmetic_calculation(5.0, 3.0, "-"), "2.0")
assert_equal(arithmetic_calculation(12.0, 3.0, "*"), "36.0")
assert_equal(arithmetic_calculation(6.0, 3.0, "/"), "2.0")
assert_equal(arithmetic_calculation(2.0, 3.0, "^"), "8.0")
assert_equal(arithmetic_calculation(4.0, 0.0, "/"), "Math Error: Cannot divide by zero!")

@route
def arithmetic(state: State) -> Page:
    """
    The setup of the Arithmetic Page included a
    CheckBox for operators and TextBox for the entering the number.
    """
    state.current_page = "Arithmetic"
    return Page(state, [
        Header("Arithmetic Calculator"),
        "Current Section: " + state.current_page + "\n",
        "You can use this calculator to perform basic arithmetic equations\n",
        "With operators/methods showing in the following list:\n",
        
         BulletedList([
            "Addition(+)",
            "Subtraction(-)",
            "Multiplication(*)",
            "Division(/)",
            "Indicies(^)"
        ]),
        
        "Enter first number:",
        TextBox("number1"),
        "\nChoose an Operator",
        SelectBox("operation", ["+", "-", "*", "/", "^"]),
        "\nEnter second number:",
        TextBox("number2"),
        Button("Calculate", calculate_arithmetic),
        "\nResult: " + str(state.last_answer),
        Button("Home", index)
    ])

@route
def calculate_arithmetic(state: State, number1: str, number2: str, operation: str) -> Page:
    """
    This is to help provide the result on the calculator and give it either
    the answer next to the button or provide a statement as an error.
    """
    if not is_valid_number(number1) or not is_valid_number(number2):
        return Page(state, [
            "Error: Please enter a number in both boxes (Number has to be valid).",
            Button("Back", arithmetic)
        ])

    first = parse_number(number1)
    second = parse_number(number2)
    
    """
    Gathers at least two numbers to perform a simple equation courtesy of addition subtraction multiplicationa amd division
    There is no round function as the number1 and number 2 is a float.
    This layout wasd inspired by AI and it is similar through out the code.
    There is more stuff to add at a later date
    """
    if operation == "/" and second == 0.0:
        return Page(state, [
            "Math Error: Cannot divide by zero!",
            Button("Back", arithmetic)
        ])
    answer = arithmetic_calculation(first, second, operation)
    state.last_answer = str(answer)
    
    expression = str(first) + " " + operation + " " + str(second)
    state.calculations.append(
        Calculation(expression, answer, "Arithmetic")
    )
    
    return arithmetic(state)


def discriminant(a: float, b: float, c: float) -> float:
    return float(np.power(b, 2) - 4 * a * c)

assert_equal(discriminant(5.0, 2.5, 2.0), -33.75)


def root_format(roots: list[float]) -> str:
    if len(roots) == 0:
        return "No real solutions"
    result = ""
    for i in range(len(roots)):
        if i > 0:
            result = result + " or "
        result = result + "x = " + str(roots[i])
    return result

assert_equal(root_format([-1.0, 5.0]), "x = -1.0 or x = 5.0")

def form_equation(a: float, b: float, c: float) -> str:
    return str(a) + "x^2 + " + str(b) + "x + " + str(c) + " = 0"

assert_equal(form_equation(1.0, 2.0, 1.0), "1.0x^2 + 2.0x + 1.0 = 0")

def solve_linear_equation(a: float, b: float, c: float) -> float:
    """
    The optimize function from SciPy is also used and it is used
    to solve equations numerically
    """
    def linear_func(x):
        return a * x + b - c
    solution_list = optimize.fsolve(linear_func, 0.0)
    return round(float(solution_list[0]), 4)
    
assert_equal(solve_linear_equation(2.0, 5.0, 10.0), 2.5)

def solve_quadratic_equation(a: float, b:float, c:float) -> list[float]:
    discriminant_value = discriminant(a, b, c)
    if discriminant_value < 0:
        return []
    roots_list = np.roots([a, b, c])
    if discriminant_value == 0:
        return [round(float(roots_list[0]), 4)]
    return [round(float(roots_list[0]), 4), round(float(roots_list[1]), 4)]
    

assert_equal(solve_quadratic_equation(1.0, 0.0, 1.0), [])
assert_equal(solve_quadratic_equation(1.0, -3.0, 2.0), [2.0, 1.0])

@route
def algebra(state: State) -> Page:
    """
    The setup of the Algebra Page included a
    SelectBox for the type of equation the user want to use
    between Linear and Quadratic and TextBox for the entering the number for that equation.
    """ 
    state.current_page = "Algebra"
    return Page(state, [
        Header("Algebra Calculator"),
        "Current Section: " + state.current_page + "\n",
        "This section of the calculator can help solve equations such as linear or quadratic. It can also help solve equation and obtain values for the give variable",
        "\nSelect equation type: Linear (ax + b) or Quadratic (ax^2 + bx + c). If you select Linear, enter c as 0",
        SelectBox("equation", ["Linear", "Quadratic"]),
        "\nEnter a value",
        TextBox("coefficient_a"),
        "\nEnter b value",
        TextBox("coefficient_b"),
        "\nEnter c value",
        TextBox("coefficient_c"),
        Button("Solve", calculate_algebra),
        "\nResult: " + str(state.last_answer),
        Button("Home", index)
    ])

@route
def calculate_algebra(state: State, equation: str, coefficient_a: str, coefficient_b: str, coefficient_c: str) -> Page:
    """
    This setups the calculation for algebra. This helps
    solve the equation from the numbers you inputted and
    put it into the equation. Then the result will give you
    the answers as a list
    """
    
    if not is_valid_number(coefficient_a) or not is_valid_number(coefficient_b) or not is_valid_number(coefficient_c):
        return Page(state, ["Error: Please enter numbers for a, b, and c (Numbers have to be valid).", Button("Back", algebra)])
    a = parse_number(coefficient_a)
    b = parse_number(coefficient_b)
    c = parse_number(coefficient_c)
    
    if a == 0.0 :
        return Page(state, [
            "Error: 'a' cannot be 0",
            Button("Back", algebra)
        ])
    
    if equation == "Linear":
        answer = solve_linear_equation(a, b, c)
        formatted_answer = "x = " + str(answer)
        expression = coefficient_a + "x + " + coefficient_b + " = " + coefficient_c
        state.last_answer = formatted_answer
        state.calculations.append(Calculation(expression, formatted_answer, "Algebra"))
    elif equation == "Quadratic":
        roots = solve_quadratic_equation(a, b, c)
        formatted_roots = root_format(roots)
        expression = form_equation(a, b, c)
        state.last_answer = formatted_roots
        state.calculations.append(Calculation(expression, formatted_roots, "Algebra"))
        
    return algebra(state)

def trig_calculator(angle: float, trig_operation: str, degree_mode: bool) -> float:
    """
    This helper function uses the NumPy library with the
    np.sin, npdeg2rad and many more to ensure the trig calculations for
    sine, cosine etc. to work. NumPy also have the code "np.pi" as a value for inputting
    pi in the calculator. The user just nee to put pi in the trig. calc.
    """
    if degree_mode == True:
        angle_in_radians = float(np.deg2rad(angle))
    else:
        angle_in_radians = angle
        
    if trig_operation == "sin":
        return round(float(np.sin(angle_in_radians)), 4)
    elif trig_operation == "cos":
        return round(float(np.cos(angle_in_radians)), 4)
    elif trig_operation == "tan":
        return round(float(np.tan(angle_in_radians)), 4)
    return 0.0
    
assert_equal(trig_calculator(0.0, "sin", True), 0.0)
assert_equal(trig_calculator(float(np.pi / 2), "sin", False), 1.0)

@route
def trigonometry(state: State) -> Page:
    """
    This sets up the page layout for the Trigonometry Page.
    This time CheckBox was used for the change between degrees and radians.
    The TextBox is still used. When the CheckBox is on, the user
    is using degrees whereas if it is off, it is using radians
    """
    state.current_page = "Trigonometry"

    return Page(state, [
        Header("Trigonometry Calculator"),
        "Current Section: " + state.current_page + "\n",
        "Use Degrees (uncheck for Radians):",
        CheckBox("degree_mode", state.settings.degree_mode),
        "\nSelect trig function:",
        SelectBox("operation", ["sin", "cos", "tan"]),
        "\nEnter angle (e.g. 45, 90, pi, pi/2, pi/4):",
        TextBox("angle"),
        Button("Calculate", calculate_trigonometry),
        "\nResult: " + str(state.last_answer),
        Button("Home", index)
    ])

@route
def calculate_trigonometry(state: State, operation: str, angle: str, degree_mode: bool ) -> Page:
    """
    In this calculator you will use trig functions to find out the values of angles. Using the NumPy, we are able to use the
    value of pi when you are find out values in radians.
    """
    
    if not is_valid_number(angle):
        return Page(state, ["Error: Please enter an angle (Angle must be valid).", Button("Back", trigonometry)])
    angle_value = parse_number(angle)
    
    state.settings.degree_mode = degree_mode
    
    if state.settings.degree_mode:
        angle_rad = np.deg2rad(angle_value)
        unit = "°"
    else:
        angle_rad = angle_value
        unit = " rad"
        
    if operation == "tan" and np.isclose(np.cos(angle_rad), 0.0):
        return Page(state, [
            "Error: tan(" + angle + ") is undefined.",
            Button("Back", trigonometry)
        ])
    
    answer = trig_calculator(angle_value, operation, state.settings.degree_mode)
    state.last_answer = str(answer)
    
    unit = "°" if state.settings.degree_mode else " rad"
    expression = operation + "(" + angle + unit +")"
    state.calculations.append(Calculation(expression, str(answer), "Trigonometry"))
    
    return trigonometry(state)

def generate_x_values(x_min: float, x_max: float, num_points: int) -> list[float]:
    """
    This heper function provides the np.linspace function. This function helps
    create a NumPy array of numbers from a set interval with even space from the equation
    """
    x_array = np.linspace(x_min, x_max, num_points)
    return x_array.tolist()

assert_equal(generate_x_values(-2, 2, 5), [-2.0, -1.0, 0.0, 1.0, 2.0])

def calculate_y_values(equation_type: str, a: float, b: float, c: float, x_values: list[float]) -> list[float]:
    """
    This heper function provides the np.array function. This function helps
    create a NumPy array of numbers from the existing data into an array used for the result
    for it to be plotted on a graph as y values
    """
    x_array = np.array(x_values)
    
    if equation_type == "Linear":
        y_array = (a * x_array) + b
    else:
        y_array = (a * np.power(x_array, 2)) + (b * x_array) + c
        
    return np.round(y_array, 2).tolist()

assert_equal(calculate_y_values("Linear", 2.0, 1.0, 0.0, [-1.0, 0.0, 1.0]), [-1.0, 1.0, 3.0])
assert_equal(calculate_y_values("Quadratic", 1.0, 0.0, -4.0, [-2.0, 0.0, 2.0]), [0.0, -4.0, 0.0])

def format_equation(equation_type: str, a: float, b: float, c: float) -> str:
    if equation_type == "Linear":
        return "y = " + str(a) + "x + " + str(b)
    return "y = " + str(a) + "x^2 + " + str(b) + "x + " + str(c)

assert_equal(format_equation("Linear", 2.0, 3.0, 0.0), "y = 2.0x + 3.0")
assert_equal(format_equation("Quadratic", 1.0, -2.0, 5.0), "y = 1.0x^2 + -2.0x + 5.0")

def build_plot(x_values: list[float], y_values: list[float], title: str, settings: Settings):
    fig, axes = plt.subplots()
    axes.plot(x_values, y_values, color=settings.line_color, label = "Function")
    x_arr = np.array(x_values)
    y_arr = np.array(y_values)
    poly_coeffs = np.polyfit(x_arr, y_arr, deg = 2)
    res = optimize.minimize_scalar(
        lambda x: np.polyval(poly_coeffs, x),
        bounds = (float(x_arr[0]), float(x_arr[-1])),
        method = "bounded"
    )
    
    min_x = round(float(res.x), 2)
    min_y = round(float(res.fun), 2)
    axes.plot(min_x, min_y, marker = "o", color = "black", label = f"Min({min_x}, {min_y})")
    axes.axhline(0, color="black", linewidth=0.8)
    axes.axvline(0, color="black", linewidth=0.8)
    axes.grid(settings.show_grid)
    axes.set_xlabel("x")
    axes.set_ylabel("y")
    axes.set_title(title)
    axes.legend()
    return fig

@route
def graph(state: State) -> Page:
    """
    This sets up the page layout for the Graphing Page.
    This page uses the SelectBox, TextBox and CheckBox.
    The SelectBox is used to select the color you want the line to be and the type
    of graph wanted to use between Linear and Quadratic
    The TextBox is used to enter a number for the equation with values of a, b, and c
    The CheckBox is used to show grid lines
    """
    state.current_page = "Graphing"
    return Page(state, [
        Header("Function Grapher"),
        "Current Section: " + state.current_page + "\n",
        "Select function type (Linear: y = ax + b | Quadratic: y = ax^2 + bx + c):",
        SelectBox("equation_type", ["Linear", "Quadratic"]),
        "\nEnter a value:",
        TextBox("coef_a"),
        "\nEnter b value:",
        TextBox("coef_b"),
        "\nEnter c value (Place 0 when selecting linear):",
        TextBox("coef_c"),
        "\nSelect line color:",
        SelectBox("line_color", ["blue", "red", "green", "purple", "orange", "black"]),
        "\nShow grid lines:",
        CheckBox("show_grid", state.settings.show_grid),
        Button("Plot Graph", plot_graph),
        Button("Home", index)
    ])


@route
def plot_graph(state: State, equation_type: str, coef_a: str, coef_b: str, coef_c: str, line_color: str, show_grid: bool) -> Page:
    """
    This is the setup to enter the numbers for the graph and it
    presents a visual picture of the graph with the equation at the top
    with grid lines being optional
    """
    if not is_valid_number(coef_a) or not is_valid_number(coef_b) or not is_valid_number(coef_c):
        return Page(state, ["Error: Please enter numbers for a, b, and c (Numbers must be valid).", Button("Back", graph)])
    a = parse_number(coef_a)
    b = parse_number(coef_b)
    c = parse_number(coef_c)
    
    state.settings.line_color = line_color
    state.settings.show_grid = show_grid
    
    x_values = generate_x_values(-10.0, 10.0, 100)
    y_values = calculate_y_values(equation_type, a, b, c, x_values)
    expression = format_equation(equation_type, a, b, c)
                
    fig = build_plot(x_values, y_values, expression, state.settings)

    state.last_answer = "Plotted " + expression
    state.calculations.append(Calculation(expression, "Graphed", "Graph"))

    return Page(state, [
        Header("Graph Result: " + expression),
        MatPlotLibPlot(),
        Button("Graph Another Function", graph),
        Button("Home", index)
    ])

@route
def calculator_history(state: State) -> Page:
    """
    This creates a history page a record for the calculation made
    when using any of the 4 calculators. It will present them as a list.
    """
    history_items = []
    
    for calc in state.calculations:
        entry = calc.category + ": " + calc.expression + "\n Answer: " + str(calc.answer)
        history_items.append(entry)
        
    if len(history_items) == 0:
        content = "No calculations"
    else:
        content = BulletedList(history_items)
    
    return Page(state, [
        Header("Calculation History"),
        content,
        Button ("Home", index)
    ])

start_server(
    State(
        calculations = [],
        settings = Settings(True, True, "blue"),
        current_page = "Home",
        last_answer = "None"
    )   
)

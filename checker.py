"""Finite counterexample search for short algebraic equation chains."""
import ast
import itertools
import operator
from fractions import Fraction

EXAMPLE="""a = b
a**2 = a*b
a**2 - b**2 = a*b - b**2
(a-b)*(a+b) = b*(a-b)
a+b = b
2*b = b"""
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}
def expression(text):
    tree=ast.parse(text.strip().replace("^","**"),mode="eval").body
    nodes=list(ast.walk(tree))
    if len(nodes)>64:raise ValueError("Please shorten this expression.")
    for n in nodes:
        if isinstance(n,ast.Constant):
            if type(n.value)!=int or abs(n.value)>10000:raise ValueError("Use small integer constants.")
        elif not isinstance(n,(ast.Name,ast.Load,ast.BinOp,ast.UnaryOp,ast.UAdd,ast.USub,ast.Pow,*OPS)):
            raise ValueError("Use variables, integers, parentheses and arithmetic operators.")
        if isinstance(n,ast.Pow):continue
        if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Pow) and not (isinstance(n.right,ast.Constant) and type(n.right.value)==int and 0<=n.right.value<=6):
            raise ValueError("Use exponents from 0 to 6.")
    return tree

def evaluate(node,values):
    if isinstance(node,ast.Constant):return Fraction(node.value)
    if isinstance(node,ast.Name):return Fraction(values[node.id])
    if isinstance(node,ast.UnaryOp):
        v=evaluate(node.operand,values)
        return -v if isinstance(node.op,ast.USub) else v
    a,b=evaluate(node.left,values),evaluate(node.right,values)
    if max(a.numerator.bit_length(),a.denominator.bit_length(),b.numerator.bit_length(),b.denominator.bit_length())>512:raise ValueError("Expression is too large.")
    return a**int(b) if isinstance(node.op,ast.Pow) else OPS[type(node.op)](a,b)

def witness_trace(lines, equations, point):
    """Replay only the failing assignment, keeping exact rational values."""
    rows = []
    for i, (left, right) in enumerate(equations):
        sides = []
        for side in (left, right):
            try:
                sides.append(str(evaluate(side, point)))
            except ZeroDivisionError:
                sides.append("undefined")
        rows.append({
            "Line": i + 1,
            "Equation": lines[i],
            "Left": sides[0],
            "Right": sides[1],
        })
    return rows


def inspect_chain(text):
    lines=[line.strip() for line in text.splitlines() if line.strip()]
    if not 2<=len(lines)<=30:raise ValueError("Enter 2 to 30 equations, starting with a premise.")
    equations=[]
    names=set()
    for line in lines:
        if line.count("=")!=1:raise ValueError("Enter one equality per line.")
        pair=[expression(part) for part in line.split("=")]
        names.update(n.id for expr in pair for n in ast.walk(expr) if isinstance(n,ast.Name))
        equations.append(pair)
    names=sorted(names)
    if len(names)>4:raise ValueError("Use up to four variables.")
    points=[dict(zip(names,vals)) for vals in itertools.product([1,0,-1,2,-2,3,-3],repeat=len(names))]
    for i,(left,right) in enumerate(equations):
        surviving=[]
        for point in points:
            try:
                a,b=evaluate(left,point),evaluate(right,point)
                if a==b:surviving.append(point);continue
                detail=f"The two sides evaluate to {a} and {b}."
            except ZeroDivisionError:detail="A denominator evaluates to zero."
            if i:
                trace = witness_trace(lines, equations[:i + 1], point)
                return {"status":"counterexample","trace":trace,"line":i+1,"equation":lines[i],"assignment":point,"detail":detail,"question":"Which operation lets you move from the preceding line to this one for these values?"}
        points=surviving
        if not points:return {"status":"inconclusive","detail":"No sampled assignment satisfies the premise."}
    return {"status":"inconclusive","detail":f"No counterexample among {len(points)} assignments satisfying the premise. Finite sampling cannot establish a proof."}


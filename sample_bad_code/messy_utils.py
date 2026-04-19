# Sample BAD code: style violations, syntax issues, no standards
# Missing module docstring, inconsistent formatting

def  bad_spacing(  x,y  ):  # extra spaces, missing spaces after comma
    return x+y

class badClassName:  # should be PascalCase but name is unclear; missing docstring
    def __init__(self):
        self.data=None  # missing space around =
        self.OTHER_CONST=42  # wrong naming for instance attr

def LongLineThatExceedsPEP8MaximumLineLengthOf88CharactersAndShouldBeSplitIntoMultipleLinesForReadability():
    pass

def no_docstring_or_types(a, b, c):  # PEP 257: missing docstring; no type hints
    d = a + b + c  # single letter names
    print(d)
    return d

import sys  # BAD: import not at top
from os import *  # BAD: wildcard import

def division_risk(numerator, denominator):  # potential ZeroDivisionError
    return numerator / denominator  # no check for zero

def potential_none_access(items):
    return items[0].upper()  # AttributeError if items empty or [0] is None

# Trailing whitespace on next line (invisible but bad)
def trailing_whitespace():    
    x = 1    
    return x    

# Mixed quotes, inconsistent
MESSAGE = 'hello'
OTHER = "world"
TEMPLATE = '''multi
line'''

# Unused variable
def unused_vars():
    result = 42
    unused = 99  # never used
    return result

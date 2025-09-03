
from secrets import choice

BASIC_WORDS = [
    "python","testing","quality","software","unit","module","thread",
    "timeout","function","variable","object","class","inheritance",
    "encapsulation","polymorphism","algorithm","debug","refactor",
    "exception","package","virtualenv","database","network","version"
]

INTERMEDIATE_PHRASES = [
    "test driven development","continuous integration","object oriented design",
    "application programming interface","software engineering","agile methodology",
    "code review culture","clean architecture","unit testing strategy",
    "python programming language","data structures and algorithms"
]

def random_word(level: str = "basic") -> str:
    level = (level or "basic").strip().lower()
    return choice(INTERMEDIATE_PHRASES) if level.startswith("i") else choice(BASIC_WORDS)

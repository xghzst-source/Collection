from tokenizer import *

class Operator:
    priority = [
        "^",
        "//",
        "/",
        "*",
        "%",
        "+",
        "-"
    ]


    simplifications = {
        "--": "+",
        "+-": "-",
        "//": "//"
    }


    def __init__(self, src: Token):
        if src.type != "SYMBOL":
            raise SyntaxError(f"Operator is token of type SYMBOL, not {src.type}")
        
        self.value = f"{src}"

        if self.value not in self.priority:
            raise ValueError(f"Unknown operator: {self.value}")
    

    def __str__(self):
        return self.value
    

    def __repr__(self):
        return f"OPERATOR({self.value})"

    
    def evaluate(self, a, b):
        match self.value:
            case "^":
                c = a ** b

            case "//":
                c = a // b
            
            case "/":
                c = a / b

            case "*":
                c = a * b

            case "%":
                c = a % b

            case "+":
                c = a + b

            case "-":
                c = a - b

        return c


class Equation:
    def __init__(self, source: str | list, tokenized=False):
        if not tokenized:
            self.token_stream = Tokenizer(source).tokens
        else:
            self.token_stream = source

        self.trim()

        self.check_nested()
        self.check_floats()

        self.set_operators()
        self.simplify_operators()

        self.assertions()

    
    def trim(self):
        for i in range(len(self.token_stream)-1, -1, -1):
            if not f"{self.token_stream[i]}".strip():
                del self.token_stream[i]


    def check_nested(self):
        for i in range(n := len(self.token_stream)):
            tkn = self.token_stream[i]

            if type(tkn) != Capsule:
                continue

            if tkn.type != "()":
                raise SyntaxError(f"Capsule type {tkn.type} is not understood in this context")
            
            solved = Equation(tkn.content, True).solve()

            self.token_stream[i] = solved


    def check_floats(self):
        while True:
            restart = False

            for i in range(n := len(self.token_stream)):
                tkn = self.token_stream[i]
                
                if f"{tkn}" != ".":
                    continue

                if (not i) | (i == n-1):
                    raise SyntaxError("Expression cannot start or end with floating point")
                
                l,r = self.token_stream[i-1:i+2:2]

                tl, tr = type(l), type(r)

                if  not ((tl == Token) & (tr == Token)):
                    raise SyntaxError("Invalid floating point expression")
                
                nl, nr = l.type == "NUMBER", r.type == "NUMBER"

                if not (nl & nr):
                    raise SyntaxError("Invalid floating point expression")
                
                self.token_stream[i-1] = Token(f"{l}.{r}")
                del self.token_stream[i:i+2]

                restart = True
                break

            if not restart:
                break

    
    def set_operators(self):
        for i in range(n := len(self.token_stream)):
            tkn = self.token_stream[i]

            if type(tkn) != Token:
                continue

            if tkn.type == "SYMBOL":
                self.token_stream[i] = Operator(tkn)
    

    def simplify_operators(self):
        while True:
            if f"{self.token_stream[0]}" == "-":
                tmp = self.token_stream[1]

                try:
                    if type(tmp) != Token:
                        raise ValueError()
                    
                    if tmp.type != "NUMBER":
                        raise ValueError()
                    
                    self.token_stream[0] = Token(f"-{tmp}")
                    del self.token_stream[1]

                    continue
                    
                except:
                    raise SyntaxError("Expression starts with invalid sequence")


            restart = False

            for i in range((n := len(self.token_stream)-1)):
                a,b = self.token_stream[i:i+2]

                if not ((type(a) == Operator) & (type(b) == Operator)):
                    continue

                a, b = (f"{i}" for i in [a,b])
                
                ab = f"{a}{b}"
                c = Operator.simplifications.get(ab)

                if not c:
                    if b == "-":
                        try:
                            tmp = self.token_stream[i+2]

                            if (type(tmp) != Token) | (tmp.type != "NUMBER"):
                                raise ValueError()
                            
                            self.token_stream[i+1] = Token(f"-{tmp}")
                            del self.token_stream[i+2]

                            restart = True
                            break
                        except:
                            pass                            

                    raise SyntaxError(f"Invalid operator combination: {ab}")
                
                self.token_stream[i] = Operator(Token(c))
                del self.token_stream[i+1]

                restart = True
                break

            if not restart:
                break
    
    
    def assertions(self):
        for i in range((n := len(self.token_stream)-1)):
            a, b = self.token_stream[i:i+2]

            ta, tb = type(a), type(b)

            oa, ob = ta == Operator, tb == Operator
            na, nb = ta == Token, tb == Token

            if ((oa ^ ob) & (na ^ nb)):
                continue
            
            raise SyntaxError(f"Invalid sequence: {a}, {b} ({ta}, {tb})")
        
    
    def solve(self):
        self.solve_steps = []

        while True:
            restart = False

            for op in Operator.priority:
                for i in range(1, (len(self.token_stream)-1)):
                    tkn = self.token_stream[i]

                    if f"{tkn}" == op:
                        a,b = [float(f"{i}") for i in self.token_stream[i-1:i+2:2]]

                        c = tkn.evaluate(a, b)

                        self.solve_steps.append(f"{a} {tkn} {b}")

                        self.token_stream[i-1] = Token(f"{c}")
                        del self.token_stream[i:i+2]

                        restart = True
                        break

                if restart:
                    break

            if not restart:
                break

        if len(self.token_stream) != 1:
            raise RuntimeError("Unexpected error, more than one item left as result")
        
        return self.token_stream[0]


def test():
    s = "((5 ^ 2) + (5 ^ 2)) ^ 0.5"
    e = Equation(s)

    result = e.solve()

    print(f"{s}\n=\n{result}")


if __name__ == "__main__":
    test()
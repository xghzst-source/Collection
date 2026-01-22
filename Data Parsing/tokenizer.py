class Capsule:
    gates = {
        "\"": "\"",
        "{": "}",
        "[": "]",
        "(": ")"
    }


    def __init__(self, data: str | list):
        self.data = [f"{i}" for i in data]

        self.trim()

        if not self.data:
            raise ValueError("Invalid capsule, empty data provided.")
        
        opener = self.data[0]
        closer = self.gates.get(opener)

        if not closer:
            raise ValueError(f"Unknown capsule opener: {opener}")
        
        if self.data[-1] != closer:
            raise SyntaxError(f"Expected {closer} to close {opener}, got {self.data[-1]} instead.")
        
        self.type = f"{opener}{closer}"

        self.content = Tokenizer(self.data[1:-1]).tokens


    def __str__(self):
        return f"{self.type[0]}{"".join(f"{i}" for i in self.content)}{self.type[1]}"


    def __repr__(self):
        return f"CAPSULE(GATE={self.type} CONTENT={self.content})"

    
    def trim(self):
        n = len(self.data)
        i = 0

        while (i < n) and not (self.data[i].strip()):
            i += 1
        s = i

        i = n-1
        while (i > 0) and not (self.data[i].strip()):
            i -= 1
        e = i

        self.data = self.data[s:e+1]


class Token:
    def __init__(self, data):
        self.data = [f"{i}" for i in data]

        self.get_type()

        self.info = f"{self.type}{f"({self})" if f"{self}".strip() else ""}"

    
    def __str__(self):
        return ("".join(i for i in self.data))
    

    def __repr__(self):
        return self.info


    def get_type(self):
        tmp = f"{self}"

        if not tmp:
            self.type = "NULL"
            return
        
        if not tmp.strip():
            if tmp == "\n":
                self.type = "NEWLINE"
            else:
                self.type = f"WHITESPACE({len(tmp)})"
            return
        
        try:
            float(tmp)
            self.type = "NUMBER"
            return
        except:
            pass

        if len(tmp) == 1:
            if tmp.isalpha():
                self.type = "CHAR"
                return
            
            self.type = "SYMBOL"
            return
        
        self.type = "KEYWORD" if any([str(i).isalpha() for i in tmp]) else "SYMBOL"


class Tokenizer:
    def __init__(self, data: str | list):
        self.data = [f"{i}" for i in data]

        self.check_escapes()
        
        self.section()

        self.check_capsules()


    def check_escapes(self):
        while True:
            n = len(self.data)
            restart = False

            for i in range(1, n):
                tkn, prev = self.data[i], self.data[i-1]

                if prev == "\\":
                    self.data[i-1] = fr"\{tkn}"
                    del self.data[i]

                    restart = True
                    break

            if not restart:
                break


    @staticmethod
    def valid_token_char(char: str):
        return char.isalnum() or char == "_"

    
    def section(self):
        sections = []

        while True:
            n = len(self.data)
            restart = False

            for i in range(n):

                char = self.data[i]
                char_type = type(char)

                if char_type != str:
                    continue

                if self.valid_token_char(char):
                    use_end = True
                    j = n-1

                    for j in range(i+1, n):
                        j_char = self.data[j]
                        j_char_type = type(j_char)

                        if j_char_type != str:
                            use_end = False
                            break

                        if not self.valid_token_char(j_char):
                            use_end = False
                            break
                    
                    j += use_end

                    current = Token(self.data[i:j])

                    sections.append(current)

                    del self.data[i:j]

                    restart = True
                    break

                else:
                    if char.strip():
                        sections.append(Token(char))
                        del self.data[i]
                    else:
                        x = i+1
                        use_end = True

                        while (x < n):
                            if self.data[x].strip():
                                use_end = False
                                break

                            x += 1

                        x += use_end

                        sections.append(Token(self.data[i:x]))
                        del self.data[i:x]

                    restart = True
                    break
            
            if not restart:
                break

        self.tokens = sections


    def check_capsules(self):
        while True:
            n = len(self.tokens)
            restart = False

            for i in range(n):
                tkn = self.tokens[i]

                if type(tkn) != Token:
                    continue

                val = str(tkn).strip()

                if val not in Capsule.gates.keys():
                    continue

                to_find = Capsule.gates.get(val)
                depth = 0
                found = False

                is_str = to_find == "\""

                for j in range(i+1, n):
                    j_tkn = self.tokens[j]

                    if type(j_tkn) != Token:
                        continue

                    tmp = str(j_tkn).strip()

                    if tmp == val and not is_str:
                        depth += 1
                        continue

                    elif tmp == to_find:
                        if depth:
                            depth -= 1
                            continue

                        found = True
                        break
                
                if not found:
                    raise SyntaxError(f"Found {val}, never closed with {to_find}")
                
                j += 1
                current = Capsule(self.tokens[i:j])

                self.tokens[i] = current
                del self.tokens[i+1:j]

                restart = True
                break

            if not restart:
                break
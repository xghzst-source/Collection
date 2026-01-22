from tokenizer import *

class JSON:
    valid_gates = {
        "{}": "map",
        "[]": "array",
        "\"\"": "string"
    }


    def __init__(self, data: str | list):
        self.token_stream = Tokenizer(data).tokens

        for i in range(len(self.token_stream)-1, -1, -1):
            tkn = self.token_stream[i]

            if type(tkn) == Token:
                if not f"{tkn}".strip():
                    del self.token_stream[i]

        if len(self.token_stream) != 1:
            raise SyntaxError(f"Expected to find ONE object in the top layer, found {len(self.token_stream)}")
        
        self.top_layer = self.token_stream[0]

        if type(self.top_layer) != Capsule:
            raise SyntaxError("Top layer object must be either array or map.")
        
        self.top_layer_type = self.valid_gates.get(self.top_layer.type)

        if (not self.top_layer_type) | (self.top_layer_type == "string"):
            raise SyntaxError(F"Invalid capsule type: {self.top_layer.type}")
        
        self.trim_top_layer()
        self.top_layer.content = self.format_floats(self.top_layer.content)

        if self.top_layer.type == "{}":
            self.extract_pairs()
            self.set_pairs()
        else:
            self.as_obj = self.to_object(self.top_layer)


    @staticmethod
    def format_floats(items):
        while True:
            restart = False

            for i in range(1, len(items)-1):
                tkn = items[i]

                if type(tkn) == Token:
                    if f"{tkn}" == ".":
                        a, b = items[i-1], items[i+1]

                        ta, tb = type(a), type(b)

                        if (ta != Token) | (tb != Token):
                            continue

                        ta, tb = a.type, b.type

                        if (ta != "NUMBER") | (tb != "NUMBER"):
                            continue

                        c = f"{a}.{b}"

                        try:
                            float(c)
                        except:
                            continue

                        items[i-1] = Token(c)
                        del items[i:i+2]

                        restart = True
                        break
            
            if not restart:
                break

        return items

    
    def trim_top_layer(self):
        n = len(self.top_layer.content)

        for i in range(n-1, -1, -1):
            token = self.top_layer.content[i]

            if type(token) != Token:
                continue

            if token.type.startswith("WHITESPACE") | (token.type == "NEWLINE"):
                del self.top_layer.content[i]


    def extract_pairs(self):
        self.pairs = []

        while True:
            n = len(self.top_layer.content)
            restart = False

            for i in range(n):
                token = self.top_layer.content[i]

                if type(token) != Token:
                    continue

                if f"{token}" == ",":
                    if i == n-1:
                        raise SyntaxError("Map cannot end with ,")
                    
                    tmp = self.top_layer.content[:i]

                    del self.top_layer.content[:i+1]

                    self.pairs.append(tmp)

                    restart = True
                    break

            if not restart:
                break

        if self.top_layer.content:   
            self.pairs.append(self.top_layer.content)


    def set_pairs(self):
        self.as_obj = {}

        n = len(self.pairs)

        for i in range(n):
            pair_info = self.pairs[i]

            if len(pair_info) != 3:
                raise SyntaxError(f"-> {pair_info}\nExpexted 3 parts in pair, got {len(pair_info)}")
            
            key, assign, value = pair_info
            key_t = type(key)

            if key_t != Capsule:
                if key.type != "NUMBER":
                    raise SyntaxError(f"Invalid key: {key}")
            
            try:
                if (type(assign) != Token) | (assign.type != "SYMBOL"):
                    raise ValueError()
                
                if f"{assign}" != ":":
                    raise ValueError()
            except:
                raise SyntaxError(f"-> {"".join(f"{i}" for i in pair_info)}\n{assign} is not a valid assignment token, expected :")
                
            key_obj = self.to_object(key)
            val_obj = self.to_object(value)
            
            self.as_obj[key_obj] = val_obj


    @staticmethod
    def to_object(item: Token | Capsule):
        item_type = type(item)

        if item_type == Token: # ALWAYS NUMBER TOKEN
            try:            
                val = float(f"{item}")
                return val if val % 1 else int(val)
            except:
                item = f"{item}".strip()

                if (item == "true") | (item == "false"):
                    return item == "true"
                
                if item == "null":
                    return None
        
        match item.type:
            case "\"\"":
                return f"{item}"[1:-1]
            
            case "[]":
                return JSON.extract_iterable(item)

            case "{}":
                return JSON(f"{item}").as_obj
            
            case _:
                raise SyntaxError(f"Unknown capsule type: {item.type}")
            

    @staticmethod
    def extract_iterable(item: Capsule):
        for i in range(len(item.content)-1, -1, -1):
            tkn = item.content[i]

            if type(tkn) == Token:
                if not f"{tkn}".strip():
                    del item.content[i]

        item.content = JSON.format_floats(item.content)

        output = []

        while True:
            n = len(item.content)

            if not n:
                break

            if n == 1:
                output.append(JSON.to_object(item.content[0]))
                del item.content[0]
                break

            a, b = item.content[0], item.content[1]

            try:
                if type(b) != Token:
                    raise Exception()

                if f"{b}" != ",":
                    raise Exception()
            except:
                raise SyntaxError(F"Invalid delimeter: {b}")

            output.append(JSON.to_object(a))
            del item.content[:2]

        return output                    


    @staticmethod
    def from_file(path: str):
        try:
            with open(path, "r") as f:
                data = f.read()
        except:
            raise FileNotFoundError(f"The following path does not exist: {path}")
        
        if not data.strip():
            raise ValueError("File empty")
        
        return JSON(data).as_obj


def test():
    src = JSON.from_file("test.json")[0]

    name = "Kenzie"

    me = src.get(name)
    partner_name = me.get("partner")

    partner = src.get(partner_name)

    print(partner)    


if __name__ == "__main__":
    test()
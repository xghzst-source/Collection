# easier to safety check the plaintext/key here since we'll need to do it everywhere else in the same way

class Cipher:
    "Base class for other ciphers, provides no functionality"

    def __init__(self, plaintext: bytes | bytearray, key: any, key_type = bytes):
        # ENFORCE EXPECTED TYPES
        try:
            self.pt = bytes(plaintext)
        except Exception as e:
            e.add_note("Invalid plaintext.")
            raise e
        
        try:
            self.key = key_type(key)
        except Exception as e:
            e.add_note("Invalid key.")
            raise e
    
        # ENSURE DATA IS PRESENT
        if not self.pt:
            raise ValueError("No plaintext provided.")
        
        if not self.key:
            raise ValueError("No key provided.")
    
        self.ptn = len(self.pt)

        # KEY MAY BE INTEGER, HAS NO TYPE ATTRIBUTE
        try:
            self.kn = len(self.key)
        except:
            self.kn = 0

    
class Caesar(Cipher):
    def __init__(self, plaintext, key: int):
        super().__init__(plaintext, key, int)


    @staticmethod
    def shift_info(ascii: int):
        # FOR THE EXAMPLES WE ONLY CARE ABOUT THE FOLLOWING TYPES
        #EVERYTHING ELSE IS LEFT AS IS

        for start, stop in {
            97: 122, # LOWERCASE (MOST COMMON)
            65: 90, # UPPERCASE
            48: 57 # NUMBERS
        }.items():
            
            if (start <= ascii <= stop):
                return (start, stop)
            
        return None
            
    
    def encrypt(self):
        output = bytearray() # BYTE ARRAY FOR MUTABILITY

        for i in range(self.ptn):
            pt_c = self.pt[i]

            # GET THE RANGE INFO AND ADJUST OR JUST MOVE ON
            info = self.shift_info(pt_c)

            # SKIP NON ALPHA-NUMERIC CHARS
            if not info:
                output.append(pt_c)
                continue

            start, end = info
            _range = end-start

            output.append(start + (((pt_c - start) + self.key) % _range))

        return bytes(output)
    

    def decrypt(self):
        # ADDING AN EXTRA ARG TO ENCRYPT IS FINE TOO, THIS IS JUST EASIER

        # PRESERVE KEY, INVERT KEY & DECRYPT
        tmp = self.key
        self.key = -self.key

        r = self.encrypt()

        # RESTORE KEY        
        self.key = tmp
        return r


class Vigenere(Cipher):
    def __init__(self, plaintext, key):
        super().__init__(plaintext, key)

    
    def shift(self, decrypt = False):
        output = bytearray()

        # TO REVERSE THE KEY IN DECRYPTION
        mp = -1 if decrypt else 1

        for i in range(self.ptn):
            pt_c = self.pt[i]

            info = Caesar.shift_info(pt_c)

            if not info:
                output.append(pt_c)
                continue

            start, end = info
            _range = end-start

            # WRAP AROUND INCASE KEY IS SHORTER THAN PT TO AVOID INDEX ERROR
            k_c = self.key[i % self.kn]

            output.append(start + (((pt_c - start) + k_c * mp) % _range))

        return bytes(output)


class XOR(Cipher):
    def __init__(self, plaintext, key):
        super().__init__(plaintext, key)

    
    def shift(self):
        output = bytearray()

        for i in range(self.ptn):
            pt_c = self.pt[i]
            k_c = self.key[i % self.kn]

            # SIMPLE AND CLEAN XOR OP
            output.append(pt_c ^ k_c)

        return bytes(output)
    

    def extra_shift(self):
        output = bytearray()

        # USE THE LENGTH AS ANOTHER VARIABLE FOR EXTRA RANDOMNESS
        x = self.ptn % 2

        for i in range(self.ptn):
            pt_c = self.pt[i]
            k_c = self.key[i % self.kn]

            # INVERT EVERY OTHER BYTE (SIMPLE TWIST)
            output.append(pt_c ^ k_c ^ x) 
            x ^= 1

        return bytes(output)


if __name__ == "__main__":
    # SET INITIAL DATA
    pt = "Hello, World!".encode()
    key = "abc123".encode()

    # INIT CIPHER OBJECT & ENCRYPT
    c = XOR(pt, key)
    hidden = c.extra_shift()

    # GET HIDDEN DATA AS STRING (MAY BREAK DEPENING ON OUTPUT BYTES DUE TO DECODING ERROR, USUALLY UNMAPPED CODES)
    hidden_str = hidden.decode()

    # RESULT PRINTED IN NEW LINE/STATEMENT AS IT MAY CONTAIN \r WHICH WILL INTERFERE WITH PREVIOUS OUTPUT
    print("Hidden: ")
    print(hidden_str)

    # RE-INIT CIPHER OBJECT WITH CIPHER-TEXT AND DECRYPT
    c = XOR(hidden, key)
    rev = c.extra_shift()

    rev_str = rev.decode()

    print(f"Revealed: {rev_str}")
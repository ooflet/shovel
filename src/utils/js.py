class JSTranspiler:
    def __init__(self):
        self.cb_counter = 0
        self.in_template = False
        self.template_delim = None

    def transpile(self, src: str) -> str:
        out = []
        indent = 0

        for raw in src.splitlines():
            line = raw.rstrip()
            stripped = line.strip()

            # -------------------------------
            # template literals: bitmap` map` tune`
            # -------------------------------
            if self.in_template:
                out.append(" " * indent + line)
                if stripped.endswith("`"):
                    self.in_template = False
                continue

            if stripped.endswith("`") and ("bitmap`" in stripped or "map`" in stripped or "tune`" in stripped):
                self.in_template = True
                out.append(" " * indent + line)
                continue

            # -------------------------------
            # strip comments
            # -------------------------------
            if not stripped or stripped.startswith("//"):
                continue

            # -------------------------------
            # keywords
            # -------------------------------
            line = stripped
            line = line.replace("let ", "").replace("const ", "")
            line = line.replace("true", "True").replace("false", "False")
            line = line.replace("&&", " and ").replace("||", " or ")

            # -------------------------------
            # else if
            # -------------------------------
            if line.startswith("else if") and line.endswith("{"):
                indent -= 4
                cond = line[line.find("(")+1:line.rfind(")")]
                out.append(" " * indent + f"elif {cond}:")
                indent += 4
                continue

            # -------------------------------
            # if
            # -------------------------------
            if line.startswith("if") and line.endswith("{"):
                cond = line[line.find("(")+1:line.rfind(")")]
                out.append(" " * indent + f"if {cond}:")
                indent += 4
                continue

            # -------------------------------
            # else
            # -------------------------------
            if line == "else {":
                indent -= 4
                out.append(" " * indent + "else:")
                indent += 4
                continue

            # -------------------------------
            # for loops: for (var i = 0; i < n; i++)
            # -------------------------------
            if line.startswith("for ("):
                header = line[5:-2]
                init, cond, _ = [p.strip() for p in header.split(";")]
                var = init.split("=")[0].replace("var", "").strip()
                start = init.split("=")[1].strip()
                end = cond.split("<")[1].strip()
                out.append(" " * indent + f"for {var} in range({start}, {end}):")
                indent += 4
                continue

            # -------------------------------
            # arrow functions
            # -------------------------------
            if "=>" in line and line.endswith("{"):
                args = line[:line.index("=>")].strip().strip("()")
                name = self._new_callback()
                out.append(" " * indent + f"def {name}({args}):")
                indent += 4
                continue

            # -------------------------------
            # function declaration
            # -------------------------------
            if line.startswith("function "):
                name = line[9:line.index("(")]
                args = line[line.index("(")+1:line.index(")")]
                out.append(" " * indent + f"def {name}({args}):")
                indent += 4
                continue

            # -------------------------------
            # block end
            # -------------------------------
            if line == "}":
                indent -= 4
                continue

            # -------------------------------
            # semicolons
            # -------------------------------
            if line.endswith(";"):
                line = line[:-1]

            out.append(" " * indent + line)

        return "\n".join(out)

    def _new_callback(self):
        self.cb_counter += 1
        return f"__js_cb_{self.cb_counter}"
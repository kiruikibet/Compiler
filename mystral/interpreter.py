import sys
from parser import (
    NumberNode, StringNode, BoolNode, NilNode, ListNode,
    VarNode, AssignNode, BinOpNode, UnaryNode,
    PrintNode, InputNode, IfNode, WhileNode, ForNode, BreakNode, ContinueNode,
    FnDefNode, ReturnNode, CallNode, LambdaNode,
    ClassDefNode, NewNode, GetAttrNode, SetAttrNode,
    IndexNode, IndexAssignNode, TypeCheckNode, ProgramNode
)

# ── Signals ───────────────────────────────────────────────────────────────────

class ReturnSignal(Exception):
    def __init__(self, value): self.value = value

class BreakSignal(Exception):
    pass

class ContinueSignal(Exception):
    pass

# ── Type System ───────────────────────────────────────────────────────────────

MYSTRAL_TYPES = {
    int:   'int',
    float: 'float',
    str:   'str',
    bool:  'bool',
    list:  'list',
    type(None): 'nil',
}

def mystral_type(val):
    if isinstance(val, MystralInstance):
        return val.class_def.name
    if isinstance(val, MystralFunction) or callable(val):
        return 'fn'
    if isinstance(val, MystralList):
        return 'list'
    return MYSTRAL_TYPES.get(type(val), 'unknown')

def type_coerce(value, hint):
    """Coerce a value to the declared type hint, raise TypeError on mismatch."""
    if hint is None:
        return value
    if hint == 'int':
        if isinstance(value, bool):
            raise TypeError(f"Type error: expected int, got bool")
        if isinstance(value, float):
            return int(value)
        if not isinstance(value, int):
            raise TypeError(f"Type error: expected int, got {mystral_type(value)}")
    elif hint == 'float':
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
        raise TypeError(f"Type error: expected float, got {mystral_type(value)}")
    elif hint == 'str':
        if not isinstance(value, str):
            raise TypeError(f"Type error: expected str, got {mystral_type(value)}")
    elif hint == 'bool':
        if not isinstance(value, bool):
            raise TypeError(f"Type error: expected bool, got {mystral_type(value)}")
    elif hint == 'list':
        if not isinstance(value, MystralList):
            raise TypeError(f"Type error: expected list, got {mystral_type(value)}")
    return value

# ── Memory Manager ────────────────────────────────────────────────────────────

class MemoryManager:
    """Simple reference-counting memory manager."""
    def __init__(self):
        self._heap = {}   # id -> (object, ref_count)
        self._next_id = 1

    def alloc(self, obj):
        oid = self._next_id
        self._next_id += 1
        self._heap[oid] = [obj, 1]
        return oid

    def retain(self, oid):
        if oid in self._heap:
            self._heap[oid][1] += 1

    def release(self, oid):
        if oid in self._heap:
            self._heap[oid][1] -= 1
            if self._heap[oid][1] <= 0:
                del self._heap[oid]

    def get(self, oid):
        return self._heap[oid][0] if oid in self._heap else None

    def stats(self):
        return f"Heap objects: {len(self._heap)}"


# ── Runtime Values ────────────────────────────────────────────────────────────

class MystralList:
    def __init__(self, elements, memory: MemoryManager):
        self.memory = memory
        self.oid = memory.alloc(self)
        self.elements = list(elements)

    def __repr__(self):
        return '[' + ', '.join(mystral_repr(e) for e in self.elements) + ']'

    def release(self):
        self.memory.release(self.oid)


class MystralFunction:
    def __init__(self, name, params, body, closure, return_type=None):
        self.name = name
        self.params = params       # list of (name, type_hint)
        self.body = body
        self.closure = closure     # captured environment
        self.return_type = return_type

    def __repr__(self):
        return f'<fn {self.name}>'


class MystralClass:
    def __init__(self, name, parent, methods, fields):
        self.name = name
        self.parent = parent       # MystralClass or None
        self.methods = methods     # dict name -> MystralFunction
        self.fields = fields       # dict name -> default value


class MystralInstance:
    def __init__(self, class_def: MystralClass, memory: MemoryManager):
        self.class_def = class_def
        self.memory = memory
        self.oid = memory.alloc(self)
        self.attrs = dict(class_def.fields)  # copy default fields

    def get_method(self, name):
        cls = self.class_def
        while cls:
            if name in cls.methods:
                return cls.methods[name]
            cls = cls.parent
        return None

    def __repr__(self):
        return f'<{self.class_def.name} instance>'

    def release(self):
        self.memory.release(self.oid)


def mystral_repr(val):
    if val is None:       return 'nil'
    if val is True:       return 'true'
    if val is False:      return 'false'
    if isinstance(val, float) and val == int(val):
        return str(int(val))
    return str(val)


# ── Environment ───────────────────────────────────────────────────────────────

class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def get(self, name):
        if name in self.vars:
            return self.vars[name]
        if self.parent:
            return self.parent.get(name)
        raise NameError(f"Undefined variable: '{name}'")

    def set(self, name, value):
        """Set in the scope where the variable already exists, else current."""
        if name in self.vars:
            self.vars[name] = value
            return
        if self.parent and self.parent.has(name):
            self.parent.set(name, value)
            return
        self.vars[name] = value

    def define(self, name, value):
        self.vars[name] = value

    def has(self, name):
        if name in self.vars: return True
        if self.parent: return self.parent.has(name)
        return False


# ── Interpreter ───────────────────────────────────────────────────────────────

class Interpreter:
    def __init__(self):
        self.memory = MemoryManager()
        self.global_env = Environment()
        self._register_builtins()

    def _register_builtins(self):
        env = self.global_env
        # functional builtins
        env.define('map',    self._builtin_map)
        env.define('filter', self._builtin_filter)
        env.define('reduce', self._builtin_reduce)
        # list builtins
        env.define('push',   self._builtin_push)
        env.define('pop',    self._builtin_pop)
        env.define('len',    self._builtin_len)
        env.define('get',    self._builtin_get)
        env.define('set',    self._builtin_set)
        # type conversion
        env.define('int',    lambda args: int(args[0]) if args else 0)
        env.define('float',  lambda args: float(args[0]) if args else 0.0)
        env.define('str',    lambda args: mystral_repr(args[0]) if args else '')
        env.define('bool',   lambda args: bool(args[0]) if args else False)
        # misc
        env.define('range',  self._builtin_range)
        env.define('type',   lambda args: mystral_type(args[0]) if args else 'nil')

    # ── Builtin functions ─────────────────────────────────────────────────────

    def _builtin_map(self, args):
        fn, lst = args[0], args[1]
        if not isinstance(lst, MystralList):
            raise TypeError("map: second argument must be a list")
        result = [self._call_fn(fn, [e]) for e in lst.elements]
        return MystralList(result, self.memory)

    def _builtin_filter(self, args):
        fn, lst = args[0], args[1]
        if not isinstance(lst, MystralList):
            raise TypeError("filter: second argument must be a list")
        result = [e for e in lst.elements if self._call_fn(fn, [e])]
        return MystralList(result, self.memory)

    def _builtin_reduce(self, args):
        fn, lst = args[0], args[1]
        if not isinstance(lst, MystralList):
            raise TypeError("reduce: second argument must be a list")
        if not lst.elements:
            raise ValueError("reduce: empty list")
        acc = lst.elements[0]
        for e in lst.elements[1:]:
            acc = self._call_fn(fn, [acc, e])
        return acc

    def _builtin_push(self, args):
        lst, val = args[0], args[1]
        if not isinstance(lst, MystralList):
            raise TypeError("push: first argument must be a list")
        lst.elements.append(val)
        return lst

    def _builtin_pop(self, args):
        lst = args[0]
        if not isinstance(lst, MystralList):
            raise TypeError("pop: argument must be a list")
        if not lst.elements:
            raise IndexError("pop: list is empty")
        return lst.elements.pop()

    def _builtin_len(self, args):
        val = args[0]
        if isinstance(val, MystralList): return len(val.elements)
        if isinstance(val, str): return len(val)
        raise TypeError(f"len: unsupported type {mystral_type(val)}")

    def _builtin_get(self, args):
        lst, idx = args[0], args[1]
        if not isinstance(lst, MystralList):
            raise TypeError("get: first argument must be a list")
        return lst.elements[int(idx)]

    def _builtin_set(self, args):
        lst, idx, val = args[0], args[1], args[2]
        if not isinstance(lst, MystralList):
            raise TypeError("set: first argument must be a list")
        lst.elements[int(idx)] = val
        return val

    def _builtin_range(self, args):
        if len(args) == 1:
            elems = list(range(int(args[0])))
        elif len(args) == 2:
            elems = list(range(int(args[0]), int(args[1])))
        else:
            elems = list(range(int(args[0]), int(args[1]), int(args[2])))
        return MystralList(elems, self.memory)

    # ── Visitor dispatch ──────────────────────────────────────────────────────

    def run(self, node, env=None):
        if env is None:
            env = self.global_env
        return self.visit(node, env)

    def visit(self, node, env):
        method = 'visit_' + type(node).__name__
        return getattr(self, method, self.no_visit)(node, env)

    def no_visit(self, node, env):
        raise RuntimeError(f"No visit method for {type(node).__name__}")

    # ── Node visitors ─────────────────────────────────────────────────────────

    def visit_ProgramNode(self, node, env):
        result = None
        for stmt in node.statements:
            result = self.visit(stmt, env)
        return result

    def visit_NumberNode(self, node, env):   return node.value
    def visit_StringNode(self, node, env):   return node.value
    def visit_BoolNode(self, node, env):     return node.value
    def visit_NilNode(self, node, env):      return None

    def visit_ListNode(self, node, env):
        elements = [self.visit(e, env) for e in node.elements]
        return MystralList(elements, self.memory)

    def visit_VarNode(self, node, env):
        return env.get(node.name)

    def visit_AssignNode(self, node, env):
        value = self.visit(node.expr, env)
        if node.type_hint:
            value = type_coerce(value, node.type_hint)
        env.set(node.name, value)
        return value

    def visit_BinOpNode(self, node, env):
        op = node.op
        # short-circuit logic
        if op == 'and':
            return self.visit(node.left, env) and self.visit(node.right, env)
        if op == 'or':
            return self.visit(node.left, env) or self.visit(node.right, env)

        left  = self.visit(node.left, env)
        right = self.visit(node.right, env)

        if op == '+':
            if isinstance(left, MystralList) and isinstance(right, MystralList):
                return MystralList(left.elements + right.elements, self.memory)
            if isinstance(left, str) or isinstance(right, str):
                return mystral_repr(left) + mystral_repr(right)
            return left + right
        if op == '-':  return left - right
        if op == '*':  return left * right
        if op == '/':
            if right == 0: raise ZeroDivisionError("Division by zero")
            return left / right
        if op == '%':  return left % right
        if op == '**': return left ** right
        if op == '==': return left == right
        if op == '!=': return left != right
        if op == '<':  return left < right
        if op == '>':  return left > right
        if op == '<=': return left <= right
        if op == '>=': return left >= right
        raise RuntimeError(f"Unknown operator: {op}")

    def visit_UnaryNode(self, node, env):
        val = self.visit(node.node, env)
        if node.op == '-':   return -val
        if node.op == 'not': return not val
        return val

    def visit_PrintNode(self, node, env):
        val = self.visit(node.expr, env)
        print(mystral_repr(val))
        return val

    def visit_InputNode(self, node, env):
        raw = input(node.prompt)
        try:    val = int(raw)
        except ValueError:
            try:    val = float(raw)
            except ValueError: val = raw
        env.set(node.name, val)
        return val

    def visit_IfNode(self, node, env):
        for cond, body in node.branches:
            if self.visit(cond, env):
                for stmt in body:
                    self.visit(stmt, env)
                return None
        for stmt in node.else_body:
            self.visit(stmt, env)
        return None

    def visit_WhileNode(self, node, env):
        while self.visit(node.condition, env):
            try:
                for stmt in node.body:
                    self.visit(stmt, env)
            except BreakSignal:
                break
            except ContinueSignal:
                continue
        return None

    def visit_ForNode(self, node, env):
        iterable = self.visit(node.iterable, env)
        if isinstance(iterable, MystralList):
            items = iterable.elements
        elif isinstance(iterable, str):
            items = list(iterable)
        else:
            raise TypeError(f"for: cannot iterate over {mystral_type(iterable)}")
        for item in items:
            loop_env = Environment(env)
            loop_env.define(node.var, item)
            try:
                for stmt in node.body:
                    self.visit(stmt, loop_env)
            except BreakSignal:
                break
            except ContinueSignal:
                continue
        return None

    def visit_BreakNode(self, node, env):    raise BreakSignal()
    def visit_ContinueNode(self, node, env): raise ContinueSignal()

    def visit_FnDefNode(self, node, env):
        fn = MystralFunction(node.name, node.params, node.body, env, node.return_type)
        env.define(node.name, fn)
        return fn

    def visit_ReturnNode(self, node, env):
        raise ReturnSignal(self.visit(node.expr, env))

    def visit_LambdaNode(self, node, env):
        return MystralFunction('<lambda>', node.params, [node.body], env)

    def visit_CallNode(self, node, env):
        callee = self.visit(node.callee, env)
        args   = [self.visit(a, env) for a in node.args]
        return self._call_fn(callee, args, env)

    def _call_fn(self, callee, args, env=None):
        if env is None:
            env = self.global_env

        # Python builtin (lambda or registered builtin)
        if callable(callee) and not isinstance(callee, MystralFunction):
            return callee(args)

        if isinstance(callee, MystralFunction):
            fn_env = Environment(callee.closure)
            for (pname, phint), arg in zip(callee.params, args):
                if phint:
                    arg = type_coerce(arg, phint)
                fn_env.define(pname, arg)
            try:
                result = None
                # body can be a list of stmts or a single expression node
                if isinstance(callee.body, list):
                    for stmt in callee.body:
                        result = self.visit(stmt, fn_env)
                else:
                    result = self.visit(callee.body, fn_env)
            except ReturnSignal as r:
                result = r.value
            if callee.return_type:
                result = type_coerce(result, callee.return_type)
            return result

        raise TypeError(f"'{mystral_type(callee)}' is not callable")

    def visit_ClassDefNode(self, node, env):
        parent = None
        if node.parent:
            parent = env.get(node.parent)
            if not isinstance(parent, MystralClass):
                raise TypeError(f"'{node.parent}' is not a class")

        # evaluate default field values
        fields = {}
        for field in node.fields:
            fields[field.name] = self.visit(field.expr, env)

        methods = {}
        for m in node.methods:
            fn = MystralFunction(m.name, m.params, m.body, env, m.return_type)
            methods[m.name] = fn

        cls = MystralClass(node.name, parent, methods, fields)
        env.define(node.name, cls)
        return cls

    def visit_NewNode(self, node, env):
        cls = env.get(node.class_name)
        if not isinstance(cls, MystralClass):
            raise TypeError(f"'{node.class_name}' is not a class")
        instance = MystralInstance(cls, self.memory)
        args = [self.visit(a, env) for a in node.args]
        # call init if defined
        init = instance.get_method('init')
        if init:
            fn_env = Environment(init.closure)
            fn_env.define('self', instance)
            for (pname, phint), arg in zip(init.params[1:], args):
                if phint:
                    arg = type_coerce(arg, phint)
                fn_env.define(pname, arg)
            try:
                for stmt in init.body:
                    self.visit(stmt, fn_env)
            except ReturnSignal:
                pass
        return instance

    def visit_GetAttrNode(self, node, env):
        obj = self.visit(node.obj, env)
        if isinstance(obj, MystralInstance):
            if node.attr in obj.attrs:
                return obj.attrs[node.attr]
            method = obj.get_method(node.attr)
            if method:
                # return a bound method (partial with self)
                def bound(args, _obj=obj, _method=method):
                    fn_env = Environment(_method.closure)
                    fn_env.define('self', _obj)
                    for (pname, phint), arg in zip(_method.params[1:], args):
                        if phint:
                            arg = type_coerce(arg, phint)
                        fn_env.define(pname, arg)
                    try:
                        result = None
                        for stmt in _method.body:
                            result = self.visit(stmt, fn_env)
                    except ReturnSignal as r:
                        result = r.value
                    return result
                return bound
            raise AttributeError(f"'{obj.class_def.name}' has no attribute '{node.attr}'")
        if isinstance(obj, MystralList):
            # list methods
            methods = {
                'push':   lambda args: (obj.elements.append(args[0]), obj)[1],
                'pop':    lambda args: obj.elements.pop(),
                'len':    lambda args: len(obj.elements),
                'get':    lambda args: obj.elements[int(args[0])],
                'set':    lambda args: obj.elements.__setitem__(int(args[0]), args[1]),
                'append': lambda args: (obj.elements.append(args[0]), obj)[1],
            }
            if node.attr in methods:
                return methods[node.attr]
            raise AttributeError(f"list has no attribute '{node.attr}'")
        raise AttributeError(f"Cannot get attribute '{node.attr}' on {mystral_type(obj)}")

    def visit_SetAttrNode(self, node, env):
        obj = self.visit(node.obj, env)
        val = self.visit(node.expr, env)
        if isinstance(obj, MystralInstance):
            obj.attrs[node.attr] = val
            return val
        raise AttributeError(f"Cannot set attribute on {mystral_type(obj)}")

    def visit_IndexNode(self, node, env):
        obj = self.visit(node.obj, env)
        idx = self.visit(node.index, env)
        if isinstance(obj, MystralList):
            return obj.elements[int(idx)]
        if isinstance(obj, str):
            return obj[int(idx)]
        raise TypeError(f"Cannot index into {mystral_type(obj)}")

    def visit_IndexAssignNode(self, node, env):
        obj = self.visit(node.obj, env)
        idx = self.visit(node.index, env)
        val = self.visit(node.expr, env)
        if isinstance(obj, MystralList):
            obj.elements[int(idx)] = val
            return val
        raise TypeError(f"Cannot index-assign into {mystral_type(obj)}")

    def visit_TypeCheckNode(self, node, env):
        val = self.visit(node.expr, env)
        return mystral_type(val)

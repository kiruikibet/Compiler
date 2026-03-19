# Mystral v2.0 - Feature showcase

# ── Types ─────────────────────────────────────────────────────────────────────
let name: str   = "Mystral"
let version: float = 2.0
let count: int  = 10
let active: bool = true

print "Language: " + name
print "Version: " + version

# ── Functions ─────────────────────────────────────────────────────────────────
fn add(a: int, b: int) -> int
  return a + b
end

fn greet(person: str)
  print "Hello, " + person + "!"
end

print add(5, 3)
greet("World")

# ── Recursion ─────────────────────────────────────────────────────────────────
fn factorial(n: int) -> int
  if n <= 1
    return 1
  end
  return n * factorial(n - 1)
end

print "10! = " + factorial(10)

# ── Lists ─────────────────────────────────────────────────────────────────────
let nums = [1, 2, 3, 4, 5]
print nums
print "Length: " + len(nums)

push(nums, 6)
print "After push: " + nums

let first = nums[0]
print "First element: " + first

# for loop over list
for n in nums
  print n
end

# ── Functional Paradigm ───────────────────────────────────────────────────────
let doubled  = map(lambda x: x * 2, nums)
let evens    = filter(lambda x: x % 2 == 0, nums)
let total    = reduce(lambda a, b: a + b, nums)

print "Doubled: " + doubled
print "Evens: "   + evens
print "Sum: "     + total

# ── Classes ───────────────────────────────────────────────────────────────────
class Animal
  fn init(self, name: str, sound: str)
    self.name = name
    self.sound = sound
  end

  fn speak(self)
    print self.name + " says " + self.sound
  end

  fn describe(self)
    return "I am " + self.name
  end
end

class Dog(Animal)
  fn init(self, name: str)
    self.name = name
    self.sound = "Woof"
  end

  fn fetch(self, item: str)
    print self.name + " fetches the " + item
  end
end

let cat = new Animal("Cat", "Meow")
cat.speak()

let dog = new Dog("Rex")
dog.speak()
dog.fetch("ball")
print dog.describe()

# ── Type checking ─────────────────────────────────────────────────────────────
print type(42)
print type("hello")
print type(nums)
print type(dog)
print type(true)

struct Person {
    let name: String
    var age: Int
}

func greet(person: Person) {
    print("Hello, \(person.name)")
}

let student = Person(name: "Anika", age: 21)
greet(person: student)

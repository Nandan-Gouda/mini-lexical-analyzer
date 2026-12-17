#include <iostream>
#include <string>

class Student {
public:
    std::string name;
    int marks;

    void display() {
        std::cout << name << ": " << marks << std::endl;
    }
};

int main() {
    Student student;
    student.name = "Aarav";
    student.marks = 92;
    student.display();
    return 0;
}

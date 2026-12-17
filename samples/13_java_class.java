public class User {
    private String name;
    private int age;

    public User(String name, int age) {
        this.name = name;
        this.age = age;
    }

    public static void main(String[] args) {
        User user = new User("Riya", 20);
        System.out.println(user.name + " " + user.age);
    }
}

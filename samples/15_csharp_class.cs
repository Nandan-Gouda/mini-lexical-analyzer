using System;

class BankAccount
{
    public string Owner = "Dev";
    public decimal Balance = 1000.50m;

    static void Main()
    {
        var account = new BankAccount();
        Console.WriteLine($"{account.Owner}: {account.Balance}");
    }
}

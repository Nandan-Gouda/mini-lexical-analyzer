const product = "Laptop";
let price = 45000;

async function calculateTotal(quantity) {
    const taxRate = 0.18;
    const total = price * quantity * (1 + taxRate);
    return total;
}

calculateTotal(2).then(value => console.log(product, value));

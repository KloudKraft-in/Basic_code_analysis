// Sample 3 - The alert says "LOW STOCK" for every product, even well-stocked ones. Why?
// Run: node stockAlert.js
async function fetchStock(sku) {
  return new Promise((resolve) => setTimeout(() => resolve({ sku, onHand: 42 }), 10));
}

async function checkStock(sku, threshold) {
  const stock = fetchStock(sku);
  console.log('stock object received:', stock);
  if (!(stock.onHand > threshold)) {
    return `${sku}: LOW STOCK`;
  }
  return `${sku}: OK`;
}

checkStock('SKU-1001', 20).then(console.log);

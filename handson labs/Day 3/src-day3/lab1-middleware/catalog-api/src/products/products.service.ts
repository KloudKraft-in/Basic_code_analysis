import { Injectable, NotFoundException } from '@nestjs/common';

interface Product {
  id: number;
  name: string;
  price?: { amount: number; currency: string };
}

@Injectable()
export class ProductsService {
  // Product 3 is a gift card: its price is chosen by the customer, so it has no list price.
  private readonly items: Product[] = [
    { id: 1, name: 'Cotton T-shirt', price: { amount: 499, currency: 'INR' } },
    { id: 2, name: 'Denim Jacket', price: { amount: 2499, currency: 'INR' } },
    { id: 3, name: 'Gift Card' },
  ];

  findOne(id: number): Product {
    const product = this.items.find((p) => p.id === id);
    if (!product) {
      throw new NotFoundException(`product ${id} not found`);
    }
    return product;
  }

  priceWithTax(id: number) {
    const product = this.findOne(id);
    const gross = Math.round(product.price.amount * 1.18);
    return { id, name: product.name, gross, currency: product.price.currency };
  }
}

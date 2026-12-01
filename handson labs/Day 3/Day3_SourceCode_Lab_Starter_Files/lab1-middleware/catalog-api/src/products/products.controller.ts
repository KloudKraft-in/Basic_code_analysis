import { Controller, Get, Param, Req, UseGuards } from '@nestjs/common';
import { ApiKeyGuard } from '../common/api-key.guard';
import { step } from '../common/log';
import { PositiveIntPipe } from './positive-int.pipe';
import { ProductsService } from './products.service';

@Controller('api/products')
@UseGuards(ApiKeyGuard)
export class ProductsController {
  constructor(private readonly products: ProductsService) {}

  // Step 5 - route handler
  @Get(':id')
  findOne(@Param('id', PositiveIntPipe) id: number, @Req() req: { id?: string }) {
    step(req.id, `5-handler ProductsController.findOne id=${id}`);
    return this.products.findOne(id);
  }

  @Get(':id/price')
  price(@Param('id', PositiveIntPipe) id: number, @Req() req: { id?: string }) {
    step(req.id, `5-handler ProductsController.price id=${id}`);
    return this.products.priceWithTax(id);
  }
}

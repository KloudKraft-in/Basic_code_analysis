import { ArgumentMetadata, BadRequestException, Injectable, PipeTransform } from '@nestjs/common';
import { step } from '../common/log';

// Step 4 - pipe: validates and converts one handler argument. Pipes do not see the request object.
@Injectable()
export class PositiveIntPipe implements PipeTransform<string, number> {
  transform(value: string, metadata: ArgumentMetadata): number {
    step(undefined, `4-pipe PositiveIntPipe ${metadata.type}:${metadata.data}=${value}`);
    const id = Number(value);
    if (!Number.isInteger(id) || id <= 0) {
      throw new BadRequestException(`${metadata.data} must be a positive integer, got '${value}'`);
    }
    return id;
  }
}

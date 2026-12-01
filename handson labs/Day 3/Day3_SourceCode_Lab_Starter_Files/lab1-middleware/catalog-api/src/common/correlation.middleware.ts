import { Injectable, NestMiddleware } from '@nestjs/common';
import { randomBytes } from 'crypto';
import { NextFunction, Request, Response } from 'express';
import { step } from './log';

// Step 1 - middleware: runs first, before NestJS knows which controller method will handle the request.
@Injectable()
export class CorrelationMiddleware implements NestMiddleware {
  use(req: Request & { id?: string }, res: Response, next: NextFunction) {
    req.id = (req.headers['x-request-id'] as string) || 'req-' + randomBytes(3).toString('hex');
    res.setHeader('x-request-id', req.id);
    step(req.id, `1-middleware CorrelationMiddleware ${req.method} ${req.originalUrl}`);
    next();
  }
}

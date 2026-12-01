import { CallHandler, ExecutionContext, Injectable, NestInterceptor } from '@nestjs/common';
import { Observable, tap } from 'rxjs';
import { step } from './log';

// Step 3 - interceptor: wraps pipes + handler. Code before next.handle() runs first,
// the tap() callbacks run after the handler finished (or failed).
@Injectable()
export class TimingInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler): Observable<unknown> {
    const req = context.switchToHttp().getRequest();
    const started = Date.now();
    step(req.id, `3-interceptor TimingInterceptor before ${context.getClass().name}.${context.getHandler().name}`);
    return next.handle().pipe(
      tap({
        next: () => step(req.id, `3-interceptor TimingInterceptor after OK ${Date.now() - started}ms`),
        error: (err) => step(req.id, `3-interceptor TimingInterceptor after ERROR ${err.name} ${Date.now() - started}ms`),
      }),
    );
  }
}

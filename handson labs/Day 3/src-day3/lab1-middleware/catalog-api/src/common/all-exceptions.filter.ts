import { ArgumentsHost, Catch, ExceptionFilter, HttpException, HttpStatus } from '@nestjs/common';
import { step } from './log';

// Step 6 - exception filter: turns ANY exception from guards, interceptors, pipes or handlers into a response.
@Catch()
export class AllExceptionsFilter implements ExceptionFilter {
  catch(exception: unknown, host: ArgumentsHost) {
    const ctx = host.switchToHttp();
    const req = ctx.getRequest();
    const res = ctx.getResponse();
    const status = exception instanceof HttpException ? exception.getStatus() : HttpStatus.INTERNAL_SERVER_ERROR;
    const err = exception as Error;
    step(req.id, `6-filter AllExceptionsFilter status=${status} ${err.name}: ${err.message}`);
    if (status >= 500) {
      console.error(err.stack);
    }
    res.status(status).json({
      statusCode: status,
      message: status >= 500 ? 'internal error' : err.message,
      path: req.originalUrl,
      requestId: req.id,
    });
  }
}

import { CanActivate, ExecutionContext, Injectable } from '@nestjs/common';
import { step } from './log';

// Step 2 - guard: decides whether the request may reach the handler. Returning false -> 403.
@Injectable()
export class ApiKeyGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    const req = context.switchToHttp().getRequest();
    const allowed = req.headers['x-api-key'] === (process.env.CATALOG_API_KEY ?? 'lab-key-123');
    step(req.id, `2-guard ApiKeyGuard ${allowed ? 'allow' : 'DENY'}`);
    return allowed;
  }
}

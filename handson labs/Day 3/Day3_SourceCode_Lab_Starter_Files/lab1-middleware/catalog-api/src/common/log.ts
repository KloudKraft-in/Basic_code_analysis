// One line per pipeline step. The number shows the step's position in the NestJS request lifecycle.
export function step(reqId: string | undefined, message: string): void {
  console.log(`${new Date().toISOString()} INFO  [catalog-api] req=${reqId ?? '-'} ${message}`);
}

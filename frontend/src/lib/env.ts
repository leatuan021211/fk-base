import "server-only";

import { z } from "zod";

const ServerEnv = z.object({
  API_BASE_URL: z.url(),
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
});
export type ServerEnv = z.infer<typeof ServerEnv>;

let cached: ServerEnv | undefined;

/** Server-only configuration, validated once. Fails closed with a clear message. */
export function serverEnv(source: NodeJS.ProcessEnv = process.env): ServerEnv {
  if (cached && source === process.env) return cached;
  const parsed = ServerEnv.safeParse(source);
  if (!parsed.success) {
    const fields = parsed.error.issues.map((issue) => issue.path.join(".")).join(", ");
    throw new Error(`Invalid server environment: ${fields}. See .env.example.`);
  }
  if (source === process.env) cached = parsed.data;
  return parsed.data;
}

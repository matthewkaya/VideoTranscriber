import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8).max(128),
});

export const projectCreateSchema = z.object({
  workspace_id: z.string().uuid(),
  name: z.string().min(2).max(255),
  slug: z.string().min(2).max(255),
  description: z.string().max(1000).optional(),
  source_type: z.string().min(2).max(50),
});

export const wizardSchema = z.object({
  current_step: z.number().min(1).max(4),
  source_payload: z.record(z.unknown()).nullable().optional(),
  media_payload: z.record(z.unknown()).nullable().optional(),
  google_payload: z.record(z.unknown()).nullable().optional(),
  ai_payload: z.record(z.unknown()).nullable().optional(),
  completed_steps: z.array(z.string()).nullable().optional(),
});

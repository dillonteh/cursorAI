import { z } from 'zod';

export const createTeamSchema = z.object({
  name: z.string().min(1).max(100)
});

export const createFacilitySchema = z.object({
  name: z.string().min(1).max(100)
});

export const createBookingSchema = z.object({
  teamId: z.number().int().positive(),
  facilityId: z.number().int().positive(),
  startTime: z.string().datetime(), // ISO string
  endTime: z.string().datetime(),
  notes: z.string().max(500).optional().default('')
}).refine((data) => new Date(data.endTime) > new Date(data.startTime), {
  message: 'endTime must be after startTime',
  path: ['endTime']
});

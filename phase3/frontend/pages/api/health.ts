import type { NextApiRequest, NextApiResponse } from 'next';

type HealthResponse = {
  status: string;
  version: string;
  service: string;
  timestamp: string;
};

/**
 * Health check endpoint for Kubernetes liveness and readiness probes
 *
 * @param req - Next.js API request
 * @param res - Next.js API response
 */
export default function handler(
  req: NextApiRequest,
  res: NextApiResponse<HealthResponse>
) {
  // Only allow GET requests
  if (req.method !== 'GET') {
    res.status(405).json({
      status: 'error',
      version: '1.0.0',
      service: 'frontend',
      timestamp: new Date().toISOString()
    });
    return;
  }

  // Return healthy status
  res.status(200).json({
    status: 'healthy',
    version: '1.0.0',
    service: 'frontend',
    timestamp: new Date().toISOString()
  });
}

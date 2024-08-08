import * as timers from 'node:timers/promises';

import { TDPClient } from 'ts-connectors-sdk';
import { v4 as uuid } from 'uuid';

interface HeartBeatOptions {
  signal: AbortSignal;
  client: TDPClient;
}

export const runHeartbeat = async ({ signal, client }: HeartBeatOptions) => {
  let consecutiveFailures = 0;

  while (!signal.aborted) {
    const requestId = uuid();
    try {
      await client.heartbeat({ requestId });
      consecutiveFailures = 0;
    } catch (e) {
      consecutiveFailures++;
      if (consecutiveFailures >= 5 && consecutiveFailures % 5 === 0) {
        client.logger.error(
          'Heartbeat is failing repeatedly, check the connection to the server',
          e as Error,
          { consecutiveFailures, requestId }
        );
      }
    }

    await timers.setTimeout(60 * 1000);
  }
};

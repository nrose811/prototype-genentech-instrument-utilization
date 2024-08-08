import {
  Api,
  ApiOtherOptions,
  ConnectorDto,
  ConnectorIncludes,
  HealthStatus,
  TDPClient,
} from 'ts-connectors-sdk';
import { runHeartbeat } from './heartbeat';

function getDataAppById(
  this: Api,
  id: string,
  {
    resolveSecrets,
    include,
  }: { resolveSecrets?: boolean; include?: ConnectorIncludes[] } = {},
  options: ApiOtherOptions = {}
) {
  return this.request<ConnectorDto>({
    path: `/v1/data-acquisition/data-apps/${id}`,
    method: 'GET',
    query: { resolveSecrets, include: include && include.join(',') },
    requestId: options?.requestId,
  });
}

const main = async () => {
  const client = new TDPClient();
  const logger = client.logger;

  const originalReload = client.reloadConnector;
  (client as any).reloadConnector = () => Promise.resolve();
  await client.init().catch((e) => {
    client.logger.error('Error initializing client', e);
    throw e;
  });

  (client.api!.v1 as any).getConnectorById = getDataAppById.bind(client.api!);
  (client as any).reloadConnector = originalReload;
  await client.reloadConnector();

  logger.info('Starting app');

  const abortController = new AbortController();

  const handleShutdown = (signal: string) => {
    logger.info('Exiting due to receiving signal', { signal });
    abortController.abort();
  };

  process.on('SIGTERM', () => handleShutdown('SIGTERM'));
  process.on('SIGINT', () => handleShutdown('SIGINT'));

  runHeartbeat({
    signal: abortController.signal,
    client,
  });
  await client.reportHealthStatus({ status: HealthStatus.HEALTHY });
};

main().catch((e) => {
  console.error('Error starting app', e);
  process.exit(1);
});

declare module "@databricks/sql" {
  export interface ConnectionOptions {
    host: string;
    path: string;
    token: string;
  }

  export interface QueryResultRow {
    [column: string]: unknown;
  }

  export class DBSQLClient {
    connect(options: ConnectionOptions): Promise<void>;
    execute<T extends QueryResultRow = QueryResultRow>(sql: string): Promise<T[]>;
    close(): Promise<void>;
  }
}

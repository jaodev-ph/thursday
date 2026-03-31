
export type CrudColumn = {
    key: string
    label: string
    sortable?: boolean
    thStyle?: Record<string, string>
    formatter?: (value: unknown, key: string, item: Record<string, unknown>) => unknown
}
  
  export type DatatableViewParams = {
    start: number
    length: number
    sortBy: string
    sortDesc: boolean
    'search[value]': string
  }
  
  export type DatatableViewResult<T = Record<string, unknown>> = {
    items: T[]
    total: number
    filtered?: number
  }
  
  export type CrudApiEndpoints = {
    read: string
    delete: string
    deleteSelected: string
  }
  
  export type CrudConfig = {
    fields: CrudColumn[]
    sort?: {
      field: string
      order: 'asc' | 'desc'
      dbMapping?: string
    }
    baseApi: string
    apiEndpoints: CrudApiEndpoints
    fieldForConfirmation?: string
    extraFilters?: Record<string, unknown>
    components?: {
      new?: string
      detail?: string
    }
  }
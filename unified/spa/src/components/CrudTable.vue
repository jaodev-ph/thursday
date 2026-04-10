<script setup lang="ts">
import axios from 'axios'
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import type { CrudConfig, CrudColumn, DatatableViewParams, 
  DatatableViewResult,
  CrudApiEndpoints
} from '@/types/crudtable.ts'

const props = withDefaults(
  defineProps<{
    title?: string
    crud: CrudConfig
    pageSizeOptions?: number[]
    initialPageSize?: number
    searchPlaceholder?: string,
  }>(),
  {
    title: 'Items',
    pageSizeOptions: () => [10, 25, 50],
    initialPageSize: 10,
    searchPlaceholder: 'Search...',
  },
)

const rows = ref<Record<string, unknown>[]>([])
const totalRows = ref(0)
const filteredRows = ref(0)
const loading = ref(false)
const errorMessage = ref('')

const currentPage = ref(1)
const pageSize = ref(props.initialPageSize)
const searchInput = ref('')
const searchValue = ref('')

const sortBy = ref(props.crud.sort?.field ?? props.crud.fields.find((column) => column.sortable)?.key ?? '')
const sortDesc = ref((props.crud.sort?.order ?? 'asc') === 'desc')
const fields = computed(() => props.crud.fields)
const requestSortBy = computed(() => {
  if (props.crud.sort?.dbMapping && sortBy.value === props.crud.sort.field) {
    return props.crud.sort.dbMapping
  }
  return sortBy.value
})

function formatFieldValue(key: string, value: unknown, item: Record<string, unknown>) {
  const col = props.crud.fields.find((c) => c.key === key)
  if (col?.formatter) {
    return col.formatter(String(value ?? ''), key, item)
  }
  return value
}

const startRow = computed(() => (filteredRows.value === 0 ? 0 : (currentPage.value - 1) * pageSize.value + 1))
const endRow = computed(() => Math.min(currentPage.value * pageSize.value, filteredRows.value))

let searchDebounce: ReturnType<typeof setTimeout> | null = null
let requestId = 0

let isAddMode = computed(() => {
  return props.crud.components && props.crud.components.new
})

watch(searchInput, (value) => {
  if (searchDebounce) {
    clearTimeout(searchDebounce)
  }
  searchDebounce = setTimeout(() => {
    searchValue.value = value.trim()
    currentPage.value = 1
  }, 300)
})

async function loadRows() {
  const activeRequestId = ++requestId
  loading.value = true
  errorMessage.value = ''

  try {
    const requestBody: DatatableViewParams & Record<string, unknown> = {
      start: (currentPage.value - 1) * pageSize.value,
      length: pageSize.value,
      sortBy: requestSortBy.value,
      sortDesc: sortDesc.value,
      'search[value]': searchValue.value,
      ...(props.crud.extraFilters ?? {}),
    }

    const { data: payload } = await axios.post<DatatableViewResult>(
      `${props.crud.baseApi}${props.crud.apiEndpoints.read}`,
      requestBody,
      { headers: { 'Content-Type': 'application/json' } },
    )

    if (activeRequestId !== requestId) {
      return
    }

    rows.value = payload.items ?? []
    totalRows.value = payload.total ?? 0
    filteredRows.value = payload.filtered ?? payload.total ?? 0
  } catch (error) {
    if (activeRequestId !== requestId) {
      return
    }
    rows.value = []
    totalRows.value = 0
    filteredRows.value = 0
    if (axios.isAxiosError(error)) {
      const status = error.response?.status
      errorMessage.value = status
        ? `Failed to load data (${status})`
        : (error.message || 'Failed to load data')
    } else {
      errorMessage.value = error instanceof Error ? error.message : 'Failed to load data'
    }
  } finally {
    if (activeRequestId === requestId) {
      loading.value = false
    }
  }
}

watch([currentPage, pageSize, searchValue, sortBy, sortDesc], loadRows, { immediate: true })

watch(pageSize, () => {
  currentPage.value = 1
})

function onSortChanged(ctx: { sortBy: string; sortDesc: boolean }) {
  console.log('onSortChanged', ctx)
  sortBy.value = ctx.sortBy
  sortDesc.value = ctx.sortDesc
}

onBeforeUnmount(() => {
  console.log('onBeforeUnmount')
  if (searchDebounce) {
    clearTimeout(searchDebounce)
  }
})
</script>

<template>
  <BCard no-body class="crud-card crud-cursor">
    <BCardHeader class="crud-header border-0">
      <div class="d-flex flex-wrap justify-content-between align-items-center gap-3">
      <h2 class="crud-title mb-0">{{ title }}</h2>
      <div class="crud-search d-flex align-items-center gap-2">
        <label class="small text-body-secondary mb-0" for="crud-search">Search</label>
        <BFormInput
          id="crud-search"
          v-model="searchInput"
          type="search"
          size="sm"
          class="crud-search-input"
          :placeholder="searchPlaceholder"
        />
      </div>
    </div>
    </BCardHeader>

    <BAlert v-if="errorMessage" variant="light" class="crud-alert border-0 small mx-0 mt-0 mb-0 rounded-0" show>
      <span class="text-danger">{{ errorMessage }}</span>
    </BAlert>

    <div class="crud-table-surface">
      <div class="crud-table-wrap">
        <BTable
          :items="rows"
          :fields="fields"
          :busy="loading"
          :sort-by="sortBy"
          :sort-desc="sortDesc"
          hover
          responsive
          show-empty
          empty-text="No records found."
          class="crud-b-table mb-0"
          @sort-changed="onSortChanged"
        >
          <template #table-busy>
            <div class="crud-busy text-center">
              <BSpinner small class="me-2 opacity-50" />
              <span class="text-body-secondary crud-busy-label">Loading</span>
            </div>
          </template>

          <template #cell(clickable)="row">
            <router-link
                v-if="props.crud.components && props.crud.components.detail && row.item && row.item._id"
                :to="{ name: props.crud.components.detail, params: { _id: row.item._id } }"
                class="crud-link"
              >
              {{
                  formatFieldValue(
                    'clickable',
                    row.value,
                    (row.item ?? {}) as Record<string, unknown>,
                  )
                }}
            </router-link>
          </template>
        </BTable>
      </div>
    </div>

    <BCardFooter class="crud-footer border-0 d-flex flex-wrap justify-content-between align-items-center gap-3">
      <p class="crud-meta mb-0">
        <template v-if="filteredRows === 0">No results</template>
        <template v-else>{{ startRow }}–{{ endRow }} of {{ filteredRows }}</template>
        <span v-if="totalRows !== filteredRows" class="crud-meta-total"> · {{ totalRows }} total</span>
      </p>

      <div class="crud-controls d-flex align-items-center gap-2">
        <label class="small text-body-secondary mb-0" for="crud-page-size">Rows</label>
        <BFormSelect
          id="crud-page-size"
          v-model="pageSize"
          size="sm"
          class="crud-page-select"
          :options="pageSizeOptions"
        />

        <BPagination
          v-model="currentPage"
          size="sm"
          :per-page="pageSize"
          :total-rows="filteredRows"
          align="end"
          class="crud-pagination mb-0"
        />
      </div>
    </BCardFooter>
  </BCard>
</template>
<!--
  Styles moved to a separate file for global registration.
  See `src/assets/styles/crud-table.css`.
  To apply globally, import in your main entry file (e.g., main.ts or App.vue):

  import '@/assets/styles/crud-table.css'
-->


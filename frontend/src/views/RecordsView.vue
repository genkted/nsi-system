<template>
  <div class="page">
    <div class="page-header">
      <div>
        <el-button link @click="$router.push('/directories')">← Справочники</el-button>
        <h2 class="page-title">{{ directory?.name || 'Записи' }}</h2>
        <div class="muted">Код: {{ directory?.code }}</div>
      </div>
      <el-button type="primary" @click="openCreate">Новая запись</el-button>
    </div>

    <div class="toolbar">
      <el-input v-model="search" placeholder="Поиск по коду или названию" clearable style="width: 280px" @keyup.enter="load" @clear="load" />
      <el-select v-model="statusFilter" placeholder="Статус" clearable style="width: 170px" @change="load">
        <el-option label="Черновик" value="draft" />
        <el-option label="На проверке" value="review" />
        <el-option label="Утверждён" value="approved" />
        <el-option label="Архив" value="archived" />
      </el-select>
      <el-button @click="load">Найти</el-button>
    </div>

    <el-card shadow="never">
      <el-table :data="records" v-loading="loading" stripe>
        <el-table-column prop="code" label="Код" width="170" />
        <el-table-column prop="name" label="Наименование" min-width="240" />
        <el-table-column label="Статус" width="130">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" effect="light">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="version" label="Версия" width="90" align="center" />
        <el-table-column label="Обновлено" width="170">
          <template #default="{ row }">{{ formatDate(row.updated_at) }}</template>
        </el-table-column>
        <el-table-column label="Действия" width="290" fixed="right">
          <template #default="{ row }">
            <el-button size="small" link type="primary" @click="$router.push(`/records/${row.id}`)">Открыть</el-button>
            <el-button v-if="row.status === 'draft' || row.status === 'approved'" size="small" link @click="edit(row)">Изменить</el-button>
            <el-button v-if="row.status === 'draft'" size="small" link @click="submit(row)">На проверку</el-button>
            <el-button v-if="row.status === 'review'" size="small" link type="success" @click="approve(row)">Утвердить</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-if="total > pageSize"
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        style="margin-top: 14px; justify-content: flex-end"
        @current-change="load"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="editing ? 'Изменить запись' : 'Новая запись'" width="620px">
      <el-form :model="form" label-position="top">
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="Код" required>
              <el-input v-model="form.code" :disabled="Boolean(editing)" />
            </el-form-item>
          </el-col>
          <el-col :span="16">
            <el-form-item label="Наименование" required>
              <el-input v-model="form.name" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row v-if="directory?.is_hierarchical" :gutter="16">
          <el-col :span="12">
            <el-form-item label="Родительская запись">
              <el-select v-model="form.parent" clearable filterable style="width: 100%">
                <el-option v-for="item in records" :key="item.id" :label="`${item.code} — ${item.name}`" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="Действует с">
              <el-date-picker v-model="form.valid_from" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Действует по">
              <el-date-picker v-model="form.valid_to" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-divider content-position="left">Атрибуты</el-divider>
        <el-row :gutter="16">
          <el-col v-for="attribute in attributes" :key="attribute.code" :span="12">
            <el-form-item :label="attribute.name" :required="attribute.is_required">
              <el-select
                v-if="attribute.data_type === 'enum'"
                v-model="form.data[attribute.code]"
                clearable
                style="width: 100%"
              >
                <el-option v-for="option in attribute.enum_values" :key="option" :label="option" :value="option" />
              </el-select>
              <el-input-number
                v-else-if="attribute.data_type === 'int' || attribute.data_type === 'decimal'"
                v-model="form.data[attribute.code]"
                :precision="attribute.data_type === 'decimal' ? 3 : 0"
                :step="attribute.data_type === 'decimal' ? 0.1 : 1"
                style="width: 100%"
              />
              <el-date-picker
                v-else-if="attribute.data_type === 'date'"
                v-model="form.data[attribute.code]"
                type="date"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
              <el-switch v-else-if="attribute.data_type === 'bool'" v-model="form.data[attribute.code]" />
              <el-input v-else v-model="form.data[attribute.code]" />
              <div v-if="attribute.data_type === 'ref'" class="muted">Код записи из справочника {{ attribute.ref_directory }}</div>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Отмена</el-button>
        <el-button type="primary" :loading="saving" @click="save">Сохранить</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import client, { errorMessage } from '../api/client'

const route = useRoute()
const directoryId = computed(() => Number(route.params.id))
const directory = ref(null)
const attributes = ref([])
const records = ref([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editing = ref(null)
const search = ref('')
const statusFilter = ref('')
const page = ref(1)
const pageSize = 50
const total = ref(0)

const form = reactive({
  code: '',
  name: '',
  parent: null,
  valid_from: null,
  valid_to: null,
  data: {},
})

const statusMap = {
  draft: { label: 'Черновик', type: 'info' },
  review: { label: 'На проверке', type: 'warning' },
  approved: { label: 'Утверждён', type: 'success' },
  archived: { label: 'Архив', type: 'danger' },
}

function statusLabel(status) {
  return statusMap[status]?.label || status
}

function statusType(status) {
  return statusMap[status]?.type || 'info'
}

function formatDate(value) {
  return value ? new Date(value).toLocaleString('ru-RU') : '—'
}

async function loadDirectory() {
  const { data } = await client.get(`/directories/${directoryId.value}/`)
  directory.value = data
  attributes.value = data.attributes || []
}

async function load() {
  loading.value = true
  try {
    const params = { directory: directoryId.value, page: page.value, page_size: pageSize }
    if (search.value) params.search = search.value
    if (statusFilter.value) params.status = statusFilter.value
    const { data } = await client.get('/records/', { params })
    records.value = data.results ?? data
    total.value = data.count ?? records.value.length
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function resetForm() {
  Object.assign(form, {
    code: '',
    name: '',
    parent: null,
    valid_from: null,
    valid_to: null,
    data: {},
  })
  for (const attribute of attributes.value) {
    form.data[attribute.code] = attribute.data_type === 'bool' ? false : null
  }
}

function openCreate() {
  editing.value = null
  resetForm()
  dialogVisible.value = true
}

function edit(row) {
  editing.value = row
  Object.assign(form, {
    code: row.code,
    name: row.name,
    parent: row.parent,
    valid_from: row.valid_from,
    valid_to: row.valid_to,
    data: {},
  })
  for (const attribute of attributes.value) {
    form.data[attribute.code] = row.data?.[attribute.code] ?? null
  }
  dialogVisible.value = true
}

async function save() {
  saving.value = true
  const payload = {
    directory: directoryId.value,
    code: form.code,
    name: form.name,
    parent: form.parent,
    valid_from: form.valid_from,
    valid_to: form.valid_to,
    data: form.data,
  }
  try {
    if (editing.value) {
      await client.put(`/records/${editing.value.id}/`, payload)
    } else {
      await client.post('/records/', payload)
    }
    dialogVisible.value = false
    await load()
    ElMessage.success('Сохранено')
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

async function submit(row) {
  try {
    await client.post(`/records/${row.id}/submit/`)
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
}

async function approve(row) {
  try {
    await ElMessageBox.confirm(`Утвердить «${row.name}»?`, 'Утверждение', { type: 'info' })
    await client.post(`/records/${row.id}/approve/`)
    await load()
    ElMessage.success('Запись утверждена')
  } catch (error) {
    if (error !== 'cancel') ElMessage.error(errorMessage(error))
  }
}

watch(
  () => route.params.id,
  async () => {
    await loadDirectory()
    await load()
  },
  { immediate: true },
)
</script>

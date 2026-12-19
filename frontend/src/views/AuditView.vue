<template>
  <div class="page">
    <div class="page-header">
      <h2 class="page-title">Журнал аудита</h2>
    </div>

    <div class="toolbar">
      <el-select v-model="actionFilter" placeholder="Действие" clearable style="width: 180px" @change="load">
        <el-option label="Создание" value="create" />
        <el-option label="Изменение" value="update" />
        <el-option label="Удаление" value="delete" />
        <el-option label="Утверждение" value="approve" />
        <el-option label="Импорт" value="import" />
        <el-option label="Вход" value="login" />
      </el-select>
      <el-select v-model="entityFilter" placeholder="Сущность" clearable style="width: 200px" @change="load">
        <el-option label="Запись" value="record" />
        <el-option label="Справочник" value="directory" />
        <el-option label="Правило" value="quality_rule" />
        <el-option label="Пользователь" value="user" />
      </el-select>
      <el-button @click="load">Обновить</el-button>
    </div>

    <el-card shadow="never">
      <el-table :data="entries" v-loading="loading" stripe>
        <el-table-column label="Дата" width="180">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column prop="actor_name" label="Пользователь" width="180" />
        <el-table-column prop="action" label="Действие" width="130" />
        <el-table-column label="Объект" width="200">
          <template #default="{ row }">{{ row.entity_type }} #{{ row.entity_id }}</template>
        </el-table-column>
        <el-table-column prop="ip" label="IP" width="140" />
        <el-table-column label="Изменения" min-width="240">
          <template #default="{ row }">
            <el-button size="small" link @click="showDetails(row)">Показать</el-button>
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

    <el-dialog v-model="detailsVisible" title="Детали события" width="720px">
      <el-row :gutter="16">
        <el-col :span="12">
          <h4>До</h4>
          <pre class="json">{{ pretty(details.before) }}</pre>
        </el-col>
        <el-col :span="12">
          <h4>После</h4>
          <pre class="json">{{ pretty(details.after) }}</pre>
        </el-col>
      </el-row>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import client, { errorMessage } from '../api/client'

const entries = ref([])
const loading = ref(false)
const actionFilter = ref('')
const entityFilter = ref('')
const page = ref(1)
const pageSize = 50
const total = ref(0)
const detailsVisible = ref(false)
const details = reactive({ before: null, after: null })

function formatDate(value) {
  return value ? new Date(value).toLocaleString('ru-RU') : '—'
}

function pretty(value) {
  return value ? JSON.stringify(value, null, 2) : '—'
}

function showDetails(row) {
  details.before = row.before
  details.after = row.after
  detailsVisible.value = true
}

async function load() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (actionFilter.value) params.action = actionFilter.value
    if (entityFilter.value) params.entity_type = entityFilter.value
    const { data } = await client.get('/audit/', { params })
    entries.value = data.results ?? data
    total.value = data.count ?? entries.value.length
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.json {
  background: #f6f8fa;
  border-radius: 8px;
  padding: 12px;
  font-size: 12px;
  max-height: 420px;
  overflow: auto;
  white-space: pre-wrap;
}
</style>

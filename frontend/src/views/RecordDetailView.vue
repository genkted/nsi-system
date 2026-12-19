<template>
  <div class="page" v-loading="loading">
    <div class="page-header">
      <div>
        <el-button link @click="goBack">← К записям</el-button>
        <h2 class="page-title">{{ record?.name || 'Запись' }}</h2>
        <div class="muted">
          {{ record?.code }} · {{ directory?.name }} ·
          <el-tag :type="statusType(record?.status)" size="small" effect="light">{{ statusLabel(record?.status) }}</el-tag>
        </div>
      </div>
      <el-space>
        <el-button v-if="record?.status === 'draft'" @click="action('submit')">На проверку</el-button>
        <el-button v-if="record?.status === 'review'" type="success" @click="action('approve')">Утвердить</el-button>
        <el-button v-if="record?.status === 'approved'" type="warning" plain @click="action('archive')">В архив</el-button>
      </el-space>
    </div>

    <el-row :gutter="16">
      <el-col :span="15">
        <el-card shadow="never">
          <template #header>Атрибуты</template>
          <el-descriptions :column="2" border>
            <el-descriptions-item v-for="attribute in attributes" :key="attribute.code" :label="attribute.name">
              {{ displayValue(attribute, record?.data?.[attribute.code]) }}
            </el-descriptions-item>
            <el-descriptions-item label="Версия">{{ record?.version }}</el-descriptions-item>
            <el-descriptions-item label="Действует с">{{ record?.valid_from || '—' }}</el-descriptions-item>
            <el-descriptions-item label="Действует по">{{ record?.valid_to || '—' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
      <el-col :span="9">
        <el-card shadow="never">
          <template #header>Служебная информация</template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="Создал">{{ record?.created_by_name || '—' }}</el-descriptions-item>
            <el-descriptions-item label="Изменил">{{ record?.updated_by_name || '—' }}</el-descriptions-item>
            <el-descriptions-item label="Утвердил">{{ record?.approved_by_name || '—' }}</el-descriptions-item>
            <el-descriptions-item label="Дата утверждения">{{ formatDate(record?.approved_at) }}</el-descriptions-item>
            <el-descriptions-item label="Путь">{{ record?.path }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never" style="margin-top: 16px">
      <template #header>История версий</template>
      <el-timeline v-if="versions.length">
        <el-timeline-item
          v-for="version in versions"
          :key="version.id"
          :timestamp="formatDate(version.changed_at)"
          placement="top"
        >
          <strong>Версия {{ version.version }}</strong>
          <span class="muted"> · {{ version.changed_by_name || 'система' }}</span>
          <div v-if="version.change_reason" class="muted">Причина: {{ version.change_reason }}</div>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-else description="Запись ещё не утверждалась" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import client, { errorMessage } from '../api/client'

const route = useRoute()
const router = useRouter()
const record = ref(null)
const directory = ref(null)
const attributes = ref([])
const versions = ref([])
const loading = ref(false)

const statusLabels = {
  draft: 'Черновик',
  review: 'На проверке',
  approved: 'Утверждён',
  archived: 'Архив',
}
const statusTypes = {
  draft: 'info',
  review: 'warning',
  approved: 'success',
  archived: 'danger',
}

function statusLabel(status) {
  return statusLabels[status] || status
}

function statusType(status) {
  return statusTypes[status] || 'info'
}

function formatDate(value) {
  return value ? new Date(value).toLocaleString('ru-RU') : '—'
}

function displayValue(attribute, value) {
  if (value === null || value === undefined || value === '') return '—'
  if (attribute.data_type === 'bool') return value ? 'Да' : 'Нет'
  return value
}

function goBack() {
  if (record.value?.directory) router.push(`/directories/${record.value.directory}/records`)
  else router.push('/directories')
}

async function load() {
  loading.value = true
  try {
    const { data } = await client.get(`/records/${route.params.id}/`)
    record.value = data
    const directoryResponse = await client.get(`/directories/${data.directory}/`)
    directory.value = directoryResponse.data
    attributes.value = directoryResponse.data.attributes || []
    versions.value = (await client.get(`/records/${data.id}/history/`)).data
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

async function action(name) {
  try {
    if (name === 'approve') {
      await ElMessageBox.confirm('Утвердить запись? Будет создан снимок версии.', 'Подтверждение', { type: 'info' })
    }
    await client.post(`/records/${record.value.id}/${name}/`)
    await load()
    ElMessage.success('Готово')
  } catch (error) {
    if (error !== 'cancel') ElMessage.error(errorMessage(error))
  }
}

watch(() => route.params.id, load, { immediate: true })
</script>

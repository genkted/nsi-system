<template>
  <div class="page">
    <div class="page-header">
      <h2 class="page-title">Дашборд качества НСИ</h2>
      <el-button :loading="loading" @click="load">Обновить</el-button>
    </div>

    <div class="stat-grid">
      <div class="stat-card">
        <div class="label">Справочники</div>
        <div class="value">{{ stats.directories }}</div>
      </div>
      <div class="stat-card">
        <div class="label">Записей всего</div>
        <div class="value">{{ stats.records }}</div>
      </div>
      <div class="stat-card">
        <div class="label">Утверждено</div>
        <div class="value">{{ stats.approved }}</div>
      </div>
      <div class="stat-card">
        <div class="label">На проверке</div>
        <div class="value">{{ stats.in_review }}</div>
      </div>
      <div class="stat-card warn">
        <div class="label">Критические замечания</div>
        <div class="value">{{ stats.critical_issues }}</div>
      </div>
      <div class="stat-card">
        <div class="label">Кандидаты в дубликаты</div>
        <div class="value">{{ stats.duplicates_pending }}</div>
      </div>
    </div>

    <el-card shadow="never">
      <template #header>Быстрые действия</template>
      <el-space wrap>
        <el-button type="primary" @click="$router.push('/directories')">Открыть справочники</el-button>
        <el-button @click="$router.push('/quality')">Проверить качество</el-button>
        <el-button @click="$router.push('/imports')">Импорт данных</el-button>
        <el-button @click="$router.push('/audit')">Журнал аудита</el-button>
      </el-space>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import client, { errorMessage } from '../api/client'

const loading = ref(false)
const stats = reactive({
  directories: 0,
  records: 0,
  approved: 0,
  in_review: 0,
  drafts: 0,
  critical_issues: 0,
  open_issues: 0,
  duplicates_pending: 0,
  audit_events_24h: 0,
})

async function load() {
  loading.value = true
  try {
    const { data } = await client.get('/stats/')
    Object.assign(stats, data)
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

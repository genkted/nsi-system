<template>
  <div class="page">
    <div class="page-header">
      <h2 class="page-title">Импорт и экспорт</h2>
      <el-space>
        <el-select v-model="directoryId" placeholder="Выберите справочник" style="width: 260px" @change="loadJobs">
          <el-option v-for="item in directories" :key="item.id" :label="`${item.code} — ${item.name}`" :value="item.id" />
        </el-select>
        <el-button :disabled="!directoryId" @click="createExport">Экспорт CSV</el-button>
      </el-space>
    </div>

    <el-row :gutter="16">
      <el-col :span="10">
        <el-card shadow="never">
          <template #header>Загрузка файла</template>
          <el-upload
            drag
            :auto-upload="false"
            :limit="1"
            accept=".csv,.xlsx"
            :on-change="onFileChange"
            :on-remove="() => (file = null)"
          >
            <div class="el-upload__text">Перетащите CSV/XLSX или нажмите для выбора</div>
          </el-upload>
          <div style="margin-top: 14px; display: flex; align-items: center; gap: 12px">
            <el-switch v-model="dryRun" active-text="Проверка без записи" />
            <el-button type="primary" :disabled="!file || !directoryId" :loading="uploading" @click="upload">
              Импортировать
            </el-button>
          </div>
          <p class="muted" style="margin-top: 12px">
            Колонки файла должны называться как коды атрибутов, плюс колонки <code>code</code> и <code>name</code>.
          </p>
        </el-card>
      </el-col>
      <el-col :span="14">
        <el-card shadow="never">
          <template #header>Задачи импорта</template>
          <el-table :data="importJobs" stripe>
            <el-table-column prop="id" label="#" width="70" />
            <el-table-column label="Файл" min-width="160">
              <template #default="{ row }">{{ fileName(row.source_file) }}</template>
            </el-table-column>
            <el-table-column label="Статус" width="130">
              <template #default="{ row }">
                <el-tag :type="jobType(row.status)" effect="light">{{ row.status_display }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="Строки" width="150">
              <template #default="{ row }">{{ row.success_rows }} / {{ row.total_rows }} (ошибок {{ row.error_rows }})</template>
            </el-table-column>
            <el-table-column label="Отчёт" width="110">
              <template #default="{ row }">
                <a v-if="row.report_url" :href="row.report_url" target="_blank">Скачать</a>
                <span v-else class="muted">—</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never" style="margin-top: 16px">
      <template #header>Задачи экспорта</template>
      <el-table :data="exportJobs" stripe>
        <el-table-column prop="id" label="#" width="70" />
        <el-table-column prop="format" label="Формат" width="100" />
        <el-table-column label="Статус" width="130">
          <template #default="{ row }">
            <el-tag :type="jobType(row.status)" effect="light">{{ row.status_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Файл" min-width="200">
          <template #default="{ row }">
            <a v-if="row.file_url" :href="row.file_url" target="_blank">Скачать</a>
            <span v-else class="muted">—</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import client, { errorMessage, unwrap } from '../api/client'

const directories = ref([])
const directoryId = ref(null)
const importJobs = ref([])
const exportJobs = ref([])
const file = ref(null)
const dryRun = ref(true)
const uploading = ref(false)

function fileName(path) {
  return path ? path.split('/').pop() : '—'
}

function jobType(status) {
  return status === 'done' ? 'success' : status === 'failed' ? 'danger' : 'warning'
}

function onFileChange(uploadFile) {
  file.value = uploadFile.raw
}

async function loadDirectories() {
  directories.value = unwrap(await client.get('/directories/'))
  if (directories.value.length) directoryId.value = directories.value[0].id
}

async function loadJobs() {
  if (!directoryId.value) return
  try {
    importJobs.value = unwrap(await client.get('/import-jobs/', { params: { directory: directoryId.value } }))
    exportJobs.value = unwrap(await client.get('/export-jobs/', { params: { directory: directoryId.value } }))
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
}

async function upload() {
  uploading.value = true
  const formData = new FormData()
  formData.append('directory', directoryId.value)
  formData.append('source_file', file.value)
  formData.append('dry_run', dryRun.value)
  try {
    await client.post('/import-jobs/', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
    ElMessage.success('Задача создана')
    file.value = null
    await loadJobs()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    uploading.value = false
  }
}

async function createExport() {
  try {
    await client.post('/export-jobs/', { directory: directoryId.value, format: 'csv' })
    await loadJobs()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
}

onMounted(async () => {
  try {
    await loadDirectories()
    await loadJobs()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
})
</script>

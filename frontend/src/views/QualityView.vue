<template>
  <div class="page">
    <div class="page-header">
      <h2 class="page-title">Качество данных</h2>
      <el-space>
        <el-select v-model="directoryId" placeholder="Выберите справочник" style="width: 260px" @change="loadAll">
          <el-option v-for="item in directories" :key="item.id" :label="`${item.code} — ${item.name}`" :value="item.id" />
        </el-select>
        <el-button type="primary" :disabled="!directoryId" :loading="running" @click="runValidation">Проверить</el-button>
        <el-button :disabled="!directoryId" @click="findDuplicates">Искать дубликаты</el-button>
      </el-space>
    </div>

    <el-card shadow="never">
      <el-tabs v-model="tab">
        <el-tab-pane label="Правила" name="rules">
          <div class="toolbar">
            <el-button size="small" type="primary" :disabled="!directoryId" @click="openRuleDialog">Добавить правило</el-button>
          </div>
          <el-table :data="rules" stripe>
            <el-table-column prop="code" label="Код" width="220" />
            <el-table-column prop="name" label="Название" min-width="220" />
            <el-table-column prop="rule_type" label="Тип" width="160" />
            <el-table-column label="Серьёзность" width="140">
              <template #default="{ row }">
                <el-tag :type="severityType(row.severity)" effect="light">{{ severityLabel(row.severity) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="Активно" width="90">
              <template #default="{ row }">{{ row.is_active ? 'Да' : 'Нет' }}</template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane :label="`Замечания (${issues.length})`" name="issues">
          <el-table :data="issues" stripe>
            <el-table-column prop="record_code" label="Код" width="140" />
            <el-table-column prop="record_name" label="Запись" min-width="200" />
            <el-table-column prop="message" label="Замечание" min-width="260" />
            <el-table-column label="Серьёзность" width="140">
              <template #default="{ row }">
                <el-tag :type="severityType(row.severity)" effect="light">{{ severityLabel(row.severity) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="Статус" width="130">
              <template #default="{ row }">
                <el-tag :type="row.status === 'open' ? 'danger' : 'success'" effect="plain">
                  {{ row.status === 'open' ? 'Открыто' : row.status === 'resolved' ? 'Устранено' : 'Игнор' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="" width="110">
              <template #default="{ row }">
                <el-button v-if="row.status === 'open'" size="small" link @click="resolveIssue(row)">Устранить</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane :label="`Дубликаты (${duplicates.length})`" name="duplicates">
          <el-table :data="duplicates" stripe>
            <el-table-column label="Запись A" min-width="200">
              <template #default="{ row }">{{ row.record_a_code }} — {{ row.record_a_name }}</template>
            </el-table-column>
            <el-table-column label="Запись B" min-width="200">
              <template #default="{ row }">{{ row.record_b_code }} — {{ row.record_b_name }}</template>
            </el-table-column>
            <el-table-column prop="score" label="Похожесть" width="120" />
            <el-table-column label="Статус" width="140">
              <template #default="{ row }">{{ row.status }}</template>
            </el-table-column>
            <el-table-column label="" width="220">
              <template #default="{ row }">
                <template v-if="row.status === 'pending'">
                  <el-button size="small" type="success" link @click="merge(row)">Объединить</el-button>
                  <el-button size="small" link @click="reject(row)">Отклонить</el-button>
                </template>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog v-model="ruleDialog" title="Новое правило качества" width="600px">
      <el-form :model="ruleForm" label-position="top">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="Код" required><el-input v-model="ruleForm.code" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Название" required><el-input v-model="ruleForm.name" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="Тип">
              <el-select v-model="ruleForm.rule_type" style="width: 100%">
                <el-option label="Обязательность" value="required" />
                <el-option label="Формат" value="format" />
                <el-option label="Диапазон" value="range" />
                <el-option label="Уникальность" value="unique" />
                <el-option label="Ссылочная целостность" value="reference" />
                <el-option label="Согласованность полей" value="cross_field" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Серьёзность">
              <el-select v-model="ruleForm.severity" style="width: 100%">
                <el-option label="Информация" value="info" />
                <el-option label="Предупреждение" value="warning" />
                <el-option label="Ошибка" value="error" />
                <el-option label="Критическая" value="critical" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="Конфигурация (JSON)">
          <el-input v-model="ruleForm.configText" type="textarea" :rows="5" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="ruleDialog = false">Отмена</el-button>
        <el-button type="primary" @click="saveRule">Сохранить</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import client, { errorMessage, unwrap } from '../api/client'

const directories = ref([])
const directoryId = ref(null)
const rules = ref([])
const issues = ref([])
const duplicates = ref([])
const tab = ref('rules')
const running = ref(false)
const ruleDialog = ref(false)

const ruleForm = reactive({
  code: '',
  name: '',
  rule_type: 'required',
  severity: 'error',
  configText: '{\n  "attribute": "grade"\n}',
})

const severityLabels = { info: 'Информация', warning: 'Предупреждение', error: 'Ошибка', critical: 'Критическая' }
const severityTypes = { info: 'info', warning: 'warning', error: 'danger', critical: 'danger' }

function severityLabel(value) {
  return severityLabels[value] || value
}

function severityType(value) {
  return severityTypes[value] || 'info'
}

async function loadDirectories() {
  directories.value = unwrap(await client.get('/directories/'))
  if (!directoryId.value && directories.value.length) {
    directoryId.value = directories.value[0].id
  }
}

async function loadAll() {
  if (!directoryId.value) return
  const params = { directory: directoryId.value }
  try {
    rules.value = unwrap(await client.get('/quality/rules/', { params }))
    issues.value = unwrap(await client.get('/quality/issues/', { params: { ...params, status: 'open' } }))
    duplicates.value = unwrap(await client.get('/quality/duplicates/', { params }))
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
}

async function runValidation() {
  running.value = true
  try {
    const { data } = await client.post('/quality/runs/', { directory: directoryId.value })
    ElMessage.success(`Проверено записей: ${data.records_checked}, замечаний: ${data.issues_count}`)
    await loadAll()
    tab.value = 'issues'
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    running.value = false
  }
}

async function findDuplicates() {
  try {
    const { data } = await client.post(`/directories/${directoryId.value}/find-duplicates/`)
    ElMessage.success(`Новых кандидатов: ${data.created}`)
    await loadAll()
    tab.value = 'duplicates'
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
}

async function resolveIssue(row) {
  try {
    await client.post(`/quality/issues/${row.id}/resolve/`)
    await loadAll()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
}

async function merge(row) {
  try {
    await ElMessageBox.confirm('Объединить записи? Вторая будет архивирована.', 'Подтверждение', { type: 'warning' })
    await client.post(`/quality/duplicates/${row.id}/merge/`)
    await loadAll()
  } catch (error) {
    if (error !== 'cancel') ElMessage.error(errorMessage(error))
  }
}

async function reject(row) {
  try {
    await client.post(`/quality/duplicates/${row.id}/reject/`)
    await loadAll()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
}

function openRuleDialog() {
  Object.assign(ruleForm, {
    code: '',
    name: '',
    rule_type: 'required',
    severity: 'error',
    configText: '{\n  "attribute": "grade"\n}',
  })
  ruleDialog.value = true
}

async function saveRule() {
  try {
    const config = JSON.parse(ruleForm.configText)
    await client.post('/quality/rules/', {
      directory: directoryId.value,
      code: ruleForm.code,
      name: ruleForm.name,
      rule_type: ruleForm.rule_type,
      severity: ruleForm.severity,
      config,
    })
    ruleDialog.value = false
    await loadAll()
    ElMessage.success('Правило создано')
  } catch (error) {
    ElMessage.error(error instanceof SyntaxError ? 'Некорректный JSON' : errorMessage(error))
  }
}

onMounted(async () => {
  try {
    await loadDirectories()
    await loadAll()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
})
</script>

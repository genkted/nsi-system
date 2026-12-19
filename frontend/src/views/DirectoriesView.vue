<template>
  <div class="page">
    <div class="page-header">
      <h2 class="page-title">Справочники</h2>
      <el-button type="primary" @click="openCreate">Новый справочник</el-button>
    </div>

    <el-card shadow="never">
      <el-table :data="directories" v-loading="loading" stripe @row-dblclick="openRecords">
        <el-table-column prop="code" label="Код" width="150" />
        <el-table-column prop="name" label="Наименование" min-width="220" />
        <el-table-column label="Иерархия" width="110">
          <template #default="{ row }">
            <el-tag :type="row.is_hierarchical ? 'success' : 'info'" effect="plain">
              {{ row.is_hierarchical ? 'дерево' : 'список' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Критичность" width="130">
          <template #default="{ row }">
            <el-tag :type="criticalityType(row.criticality_level)" effect="light">
              {{ criticalityLabel(row.criticality_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="records_count" label="Записей" width="100" align="right" />
        <el-table-column label="Мой доступ" width="130">
          <template #default="{ row }">{{ levelLabel(row.my_level) }}</template>
        </el-table-column>
        <el-table-column label="Действия" width="230" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="openRecords(row)">Записи</el-button>
            <el-button size="small" link @click="openEdit(row)">Изменить</el-button>
            <el-button size="small" type="danger" link @click="remove(row)">Удалить</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="editing ? 'Изменить справочник' : 'Новый справочник'" width="520px">
      <el-form :model="form" label-position="top">
        <el-form-item label="Код" required>
          <el-input v-model="form.code" :disabled="Boolean(editing)" placeholder="materials" />
        </el-form-item>
        <el-form-item label="Наименование" required>
          <el-input v-model="form.name" placeholder="Материалы" />
        </el-form-item>
        <el-form-item label="Описание">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="Иерархический">
          <el-switch v-model="form.is_hierarchical" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Отмена</el-button>
        <el-button type="primary" :loading="saving" @click="save">Сохранить</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import client, { errorMessage, unwrap } from '../api/client'

const router = useRouter()
const directories = ref([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editing = ref(null)
const form = reactive({ code: '', name: '', description: '', is_hierarchical: false })

const criticalityLabels = {
  low: 'Низкая',
  medium: 'Средняя',
  high: 'Высокая',
  critical: 'Критическая',
}
const levelLabels = {
  read: 'Чтение',
  edit: 'Редактирование',
  approve: 'Утверждение',
  admin: 'Администрирование',
}

function criticalityLabel(value) {
  return criticalityLabels[value] || value
}

function criticalityType(value) {
  return value === 'critical' ? 'danger' : value === 'high' ? 'warning' : value === 'low' ? 'info' : ''
}

function levelLabel(value) {
  return levelLabels[value] || '—'
}

async function load() {
  loading.value = true
  try {
    directories.value = unwrap(await client.get('/directories/'))
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function resetForm() {
  Object.assign(form, { code: '', name: '', description: '', is_hierarchical: false })
}

function openCreate() {
  editing.value = null
  resetForm()
  dialogVisible.value = true
}

function openEdit(row) {
  editing.value = row
  Object.assign(form, {
    code: row.code,
    name: row.name,
    description: row.description,
    is_hierarchical: row.is_hierarchical,
  })
  dialogVisible.value = true
}

async function save() {
  saving.value = true
  try {
    if (editing.value) {
      await client.put(`/directories/${editing.value.id}/`, form)
    } else {
      await client.post('/directories/', form)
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

async function remove(row) {
  try {
    await ElMessageBox.confirm(`Удалить справочник «${row.name}»?`, 'Подтверждение', {
      type: 'warning',
    })
    await client.delete(`/directories/${row.id}/`)
    await load()
    ElMessage.success('Удалено')
  } catch (error) {
    if (error !== 'cancel') ElMessage.error(errorMessage(error))
  }
}

function openRecords(row) {
  router.push(`/directories/${row.id}/records`)
}

onMounted(load)
</script>

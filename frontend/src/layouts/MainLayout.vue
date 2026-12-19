<template>
  <el-container class="layout">
    <el-aside width="232px" class="aside">
      <div class="brand">НСИ · Металлургия</div>
      <el-menu :default-active="active" router class="menu">
        <el-menu-item index="/dashboard">Дашборд</el-menu-item>
        <el-menu-item index="/directories">Справочники</el-menu-item>
        <el-menu-item index="/quality">Качество данных</el-menu-item>
        <el-menu-item index="/imports">Импорт / экспорт</el-menu-item>
        <el-menu-item index="/audit">Журнал аудита</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="muted">Единое информационное пространство НСИ</div>
        <el-dropdown @command="onCommand">
          <span class="user">{{ auth.displayName }}</span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="logout">Выйти</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const active = computed(() => {
  const path = route.path
  if (path.startsWith('/directories') || path.startsWith('/records')) return '/directories'
  if (path.startsWith('/quality')) return '/quality'
  if (path.startsWith('/imports')) return '/imports'
  if (path.startsWith('/audit')) return '/audit'
  return path
})

async function onCommand(command) {
  if (command === 'logout') {
    await auth.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.layout {
  height: 100vh;
}

.aside {
  background: #1f2d3d;
  color: #fff;
}

.brand {
  height: 60px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  font-weight: 600;
  font-size: 15px;
  letter-spacing: 0.3px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.menu {
  border-right: none;
  background: transparent;
  --el-menu-bg-color: transparent;
  --el-menu-text-color: #c7d0dc;
  --el-menu-hover-bg-color: rgba(255, 255, 255, 0.06);
  --el-menu-active-color: #ffffff;
}

.menu :deep(.el-menu-item.is-active) {
  background: #2b6cb0;
}

.header {
  background: #fff;
  border-bottom: 1px solid #e6eaf0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}

.user {
  cursor: pointer;
  font-weight: 500;
  color: #1f2d3d;
}

.main {
  padding: 0;
  background: #f4f6f9;
  overflow-y: auto;
}
</style>

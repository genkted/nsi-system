import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/LoginView.vue'),
    meta: { public: true },
  },
  {
    path: '/',
    component: () => import('../layouts/MainLayout.vue'),
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', name: 'dashboard', component: () => import('../views/DashboardView.vue') },
      { path: 'directories', name: 'directories', component: () => import('../views/DirectoriesView.vue') },
      {
        path: 'directories/:id/records',
        name: 'records',
        component: () => import('../views/RecordsView.vue'),
        props: true,
      },
      { path: 'records/:id', name: 'record-detail', component: () => import('../views/RecordDetailView.vue'), props: true },
      { path: 'quality', name: 'quality', component: () => import('../views/QualityView.vue') },
      { path: 'imports', name: 'imports', component: () => import('../views/ImportsView.vue') },
      { path: 'audit', name: 'audit', component: () => import('../views/AuditView.vue') },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.public) {
    return auth.token ? '/dashboard' : true
  }
  if (!auth.token) {
    return '/login'
  }
  if (!auth.user) {
    try {
      await auth.fetchMe()
    } catch {
      return '/login'
    }
  }
  return true
})

export default router

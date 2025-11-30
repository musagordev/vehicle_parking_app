import { createRouter, createWebHistory } from 'vue-router'
import { authStore } from '@/stores/auth'
import Login from '../views/Login.vue'
import Home from '../views/Home.vue'
import Register from '../views/Register.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import ParkingLotView from '../views/ParkingLotView.vue'
import AdminUserView from '@/views/AdminUserView.vue'
import PassiveParkingLots from '@/views/PassiveParkingLots.vue'
import UserDashboard from '@/views/UserDashboard.vue'
import UserRevervations from '@/views/UserRevervations.vue'
import AdminSummary from '@/views/AdminSummary.vue'
import UserSummary from '@/views/UserSummary.vue'
import AdminSearch from '@/views/AdminSearch.vue'
import EditProfile from '@/views/EditProfile.vue'
import Unauthorized from '@/views/Unauthorized.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path:'/',
      name:'home',
      component: Home
    },
    {
      path:'/unauthorized',
      name:'unauthorized',
      component: Unauthorized
    },
    {
      path:'/login',
      name:'login',
      component: Login
    },
    {
      path:'/register',
      name:'register',
      component: Register
    },
    {
      path:'/admin-dashboard',
      name:'admin-dashboard',
      component: AdminDashboard,
      meta: { 
        userAuth: true, 
        adminCheck: true 
      }
    },
    {
      path:'/view-parking-lot/:lot_id',
      name:'view-parking-lot',
      component: ParkingLotView,
      meta: { 
        userAuth: true, 
        adminCheck: true 
      }
    },
    {
      path:'/admin-user-view',
      name:'admin-user-view',
      component: AdminUserView,
      meta: { 
        userAuth: true, 
        adminCheck: true 
      }
    },
    {
      path:'/admin-deleted-parking-lots',
      name:'admin-deleted-parking-lots',
      component: PassiveParkingLots,
      meta: { 
        userAuth: true, 
        adminCheck: true 
      }
    },
    {
      path:'/admin-summary',
      name:'admin-summary',
      component: AdminSummary,
      meta: { 
        userAuth: true, 
        adminCheck: true 
      }
    },
    {
      path:'/admin-search',
      name:'admin-search',
      component: AdminSearch,
      meta: { 
        userAuth: true, 
        adminCheck: true 
      }
    },
    {
      path:'/edit-profile',
      name:'edit-profile',
      component: EditProfile,
      meta: { 
        userAuth: true
      }
    },
    {
      path:'/user-dashboard',
      name:'user-dashboard',
      component: UserDashboard,
      meta: { 
        userAuth: true
      }
    },
    {
      path:'/user-my-reservations',
      name:'user-my-reservations',
      component: UserRevervations,
      meta: { 
        userAuth: true
      }
    },
    {
      path:'/user-summary',
      name:'user-summary',
      component: UserSummary,
      meta: { 
        userAuth: true
      }
    },
  ],
})

router.beforeEach((to, from, next) => {
  const userAuthStore = authStore();

  if (to.meta.userAuth && !userAuthStore.userLoggedIn){
    return next('/login')
  }

  if (to.meta.adminCheck && !userAuthStore.isAdmin){
    console.log("This page is for admin! You are unauthorized!")
    return next('/')
  }

  next()
})

export default router

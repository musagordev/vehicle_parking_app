<script setup>
  import { authStore } from '@/stores/auth'
  const authUserStore = authStore()
</script>

<template>
  <div class="container my-5">
    <div class="d-flex justify-content-center align-items-center mt-5">
      <div class="card bg-light">
        <div class="card-body">
          <h1><b>401 Error!</b></h1>
          <h2 class="border-bottom text-danger">Token expired... You logged out!</h2>
          <p>Please login again!</p>
        </div>
      </div>
    </div>    
  </div>
    
</template>
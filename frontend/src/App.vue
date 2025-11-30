<script setup>
  import { authStore } from '@/stores/auth'
  const authUserStore = authStore()
</script>

<template>
  <header>
    <nav class="navbar navbar-expand-lg navbar-light-custom bg-light" style="border-radius: 0.1em;">
    <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarSupportedContent" aria-controls="navbarSupportedContent" aria-expanded="false" aria-label="Toggle navigation">
      <span class="navbar-toggler-icon"></span>
    </button>
      <div class="collapse navbar-collapse" id="navbarSupportedContent">
      <template v-if="authUserStore.userLoggedIn">
        <ul class="navbar-nav mr-auto">
          <RouterLink class="navbar-brand" id="navlink" to='/'>Welcome, {{ authUserStore.user?.username }}</RouterLink>
        </ul>
        <ul class="navbar-nav mx-auto" v-if="authUserStore.user.roles_id==1">
          <RouterLink class="nav-link border-right" to="/admin-dashboard">Dashboard</RouterLink>
          <RouterLink class="nav-link border-right" to="/admin-user-view">Users</RouterLink>
          <RouterLink class="nav-link border-right" to="/admin-search">Search</RouterLink>
          <RouterLink class="nav-link border-right" to="/admin-deleted-parking-lots">Deleted Parking Lots</RouterLink>
          <RouterLink class="nav-link border-right" to="/admin-summary">Summary</RouterLink>
          <RouterLink class="nav-link" to="/edit-profile">Edit Profile</RouterLink>
        </ul>
        <ul class="navbar-nav mx-auto" v-else-if="authUserStore.user.roles_id==0">
          <RouterLink class="nav-link border-right" to="/user-dashboard">Dashboard</RouterLink>
          <RouterLink class="nav-link border-right" to="/user-my-reservations">My Reservations</RouterLink>
          <RouterLink class="nav-link border-right" to="/user-summary">Summary</RouterLink>
          <RouterLink class="nav-link" to="/edit-profile">Edit Profile</RouterLink>
        </ul>
        <ul class="navbar-nav ml-auto">
          <a href="#" class="nav-link" @click.prevent="authUserStore.logout">Logout</a>
        </ul>
      </template>
      <template v-else>
        <ul class="navbar-nav mr-auto">
          <RouterLink class="navbar-brand" to='/'>Home</RouterLink>
        </ul>
        <ul class="navbar-nav ml-auto">
            <RouterLink to='/login' class='nav-link mr-2'>Login</RouterLink>
            <RouterLink to='/register' class="nav-link">Register</RouterLink>
        </ul>
      </template>
      </div>
    </nav>
  </header>
  
  <main>
    <RouterView />
  </main>

  <footer>
  </footer>
</template>

<style scoped>
</style>

<script setup>
import { ref } from 'vue'
import { authStore } from '@/stores/auth'

const uname=ref('')
const password = ref('')
const errorMessage = ref(null)

const authUserStore = authStore()

const authLogin = async () => {
    errorMessage.value = null
    try{
        await authUserStore.login(uname.value,password.value)
    }catch(e){
        errorMessage.value = e.message
    }
}
</script>

<template>
    <div class="container">
        <div v-if="errorMessage">
            <p class="alert alert-danger col align-self-center"> {{ errorMessage }} </p>
        </div>
        <div class="d-flex justify-content-center align-items-center mt-5">
            <div class="card bg-dark text-white">
                <div class="card-body p-5 text-center">
                    <h3> USER LOGIN </h3>
                    <form @submit.prevent="authLogin">
                        <div class="form-group">
                            <input type="text" id="uname" class="form-control" placeholder="Username" v-model="uname" required>
                        </div>
                        <div>
                            <input type="password" class="form-control" placeholder="Password" id="password" v-model="password" required>
                        </div>
                        <div>
                            <button class="btn btn-block btn-secondary" type="submit">Login</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
    form div { margin-bottom: 5px; }
    input { width: 300px; }
    div .card {border-radius:1rem;}
    div .alert {text-align:center; margin-top: 30px;}
</style>
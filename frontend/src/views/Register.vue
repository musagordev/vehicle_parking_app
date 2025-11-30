<script setup>
import { ref } from 'vue'
import { authStore } from '@/stores/auth'

const uname=ref('')
const fname=ref('')
const email=ref('')
const password=ref('')
const c_password=ref('')
const address=ref('')
const ucity=ref('')
const pincode=ref('')
const authUserStore = authStore()

const errorMessage = ref(null)

const userRegister = async () => {
    errorMessage.value = null;
    try{
        if(password.value==c_password.value){
            await authUserStore.register(uname.value,fname.value,email.value,password.value, address.value, ucity.value, pincode.value)
        }else{
            errorMessage.value="Passwords are not matching!"
            password.value=''
            c_password.value=''
        }
    }catch(e){
        errorMessage.value=e.message
        password.value=''
        c_password.value=''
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
                    <h3> USER REGISTER </h3>
                    <form @submit.prevent="userRegister">
                        <div class="form-group">
                            <label>Username</label>
                            <input type="text" id="uname" class="form-control" v-model="uname" required>
                        </div>
                        <div class="form-group">
                            <label>Full Name</label>
                            <input type="text" id="fname" class="form-control" v-model="fname" required>
                        </div>
                        <div class="form-group">
                            <label>E-mail</label>
                            <input type="email" id="email" class="form-control" v-model="email" required>
                        </div>
                        <div>
                            <label>Password</label>
                            <input type="password" class="form-control" id="password" v-model="password" required>
                        </div>
                        <div>
                            <label>Confirm Password</label>
                            <input type="password" class="form-control" id="c_password" v-model="c_password" required>
                        </div>
                        <div class="form-group">
                            <label>Address</label>
                            <textarea rows="2" type="text" size="text" id="address" class="form-control" v-model="address" required></textarea>
                        </div>
                        <div class="form-group">
                            <label>City</label>
                            <input type="text" id="ucity" class="form-control" v-model="ucity" required>
                        </div>
                        <div class="form-group">
                            <label>Pin Code</label>
                            <input type="number" id="pincode" class="form-control" v-model="pincode" required>
                        </div>
                        <div>
                            <button class="btn btn-block btn-secondary" type="submit">Register</button>
                        </div>
                    </form>
                </div>
             </div>
        </div>
    </div>
</template>

<style scoped>
    form div { margin-bottom: 5px; }
    input { width: 400px; }
    div .card {border-radius:1rem;}
    div .alert {text-align:center; margin-top: 30px;}
</style>
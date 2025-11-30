<script setup>
    import { ref, onMounted } from 'vue'
    import { authStore } from '@/stores/auth';

    const authUserStore = authStore()
    const user = ref('')
    const errorMessage = ref('')
    const successMessage = ref('')
    const isLoading = ref(true)

    const fullname = ref('')
    const address = ref('')
    const city = ref('')
    const pincode = ref('')
    const con_password = ref('')

    const old_password = ref('')
    const new_password = ref('')
    const new2_password = ref('')

    const editModal = ref(false)
    const changePassword = ref(false)

    const fetchUser = async () => {
        try{
            const response = await fetch('http://localhost:5000/api/userinfo', {
                method:'GET',
                headers:{'Authorization':`Bearer ${authUserStore.token}`}
            })

            const data = await response.json()

            if (!response.ok){
                throw new Error(data.message || "Error while editing!")
            }

            user.value = data.user
        }catch(e){
            errorMessage.value=e.message
        }finally{
            isLoading.value=false
        }
    }

    const editUser = async () => {
        try{
            const response = await fetch('http://localhost:5000/api/edit_profile',{
                method:'POST',
                headers:{
                    'Content-Type':'application/json',
                    'Authorization':`Bearer ${authUserStore.token}`
                },
                body: JSON.stringify({fullname:fullname.value, address:address.value, pincode: pincode.value, city:city.value, con_password:con_password.value})
            })

            const data = await response.json()

            if (!response.ok){
                throw new Error(data.message || 'There is an error')
            }

            successMessage.value = data.message

            closeModal()
            await fetchUser()
        }catch(e){
            errorMessage.value = e.message
        }
    }

    const editPassword = async () =>{
        try{
            const response = await fetch('http://localhost:5000/api/change_password',{
                method:'POST',
                headers:{
                    'Content-Type':'application/json',
                    'Authorization':`Bearer ${authUserStore.token}`
                },
                body:JSON.stringify({old_password:old_password.value, new_password:new_password.value, new2_password:new2_password.value})
            })
            const data = await response.json()

            if (!response.ok){
                throw new Error(data.message || 'There is an error')
            }

            successMessage.value = data.message

            closeModal()
            await fetchUser()
        }catch(e){
            errorMessage.value = e.message
        }
    }

    const actionEdit = async () => {
        editModal.value = true
        changePassword.value = false
        errorMessage.value = ''
        successMessage.value = ''
        changePassword.value =false
        fullname.value = user.value.full_name
        address.value = user.value.address
        city.value = user.value.user_city
        pincode.value = user.value.pin_code
    }

        const actionPassword = async () => {
        editModal.value = false
        changePassword.value = true
        errorMessage.value = ''
        successMessage.value = ''
    }

    const closeModal = async () => {
        editModal.value = false
        changePassword.value =false
        fullname.value = ''
        address.value = ''
        city.value = ''
        pincode.value = ''
        con_password.value=''
        errorMessage.value = ''
    }

    onMounted(() => {
        fetchUser()
    })
</script>

<template>
    <div class="container my-5">
        <div id="divid" class="d-flex justify-content-center align-text-center">
            <h1> User Profile </h1>
        </div>
        <div v-if="isLoading">Yükleniyor... <i class="bi bi-hourglass-split"></i> </div>
        <div v-else-if="errorMessage">
            <p class="alert alert-danger col align-self-center"> <i class="bi bi-exclamation-triangle-fill"></i> {{ errorMessage }} </p>
        </div>
        <div v-else-if="successMessage">
            <p class="alert alert-success col align-self-center"><i class="bi bi-check-circle-fill"></i> {{ successMessage }} </p>
        </div>
            <div class="d-flex justify-content-center align-items-center row">
                <div class="card bg-light mr-auto col" style="border-radius: 1rem; width:600px;">
                    <div class="card-body ml-3 mr-3">
                        <div class="row border-bottom py-2">
                            <div class="col border-right">User ID </div>
                            <div class="col"> #{{user.id}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col border-right">Username </div>
                            <div class="col"> @{{user.username}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col border-right">E-mail </div>
                            <div class="col"> {{user.email}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col border-right">Full Name </div>
                            <div class="col"> {{user.full_name}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col border-right">Address </div>
                            <div class="col"> {{user.address}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col border-right">City </div>
                            <div class="col"> {{user.user_city}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col border-right">Pin Code </div>
                            <div class="col"> {{user.pin_code}}</div>
                        </div>
                        <div class="row py-2">
                            <button @click="actionEdit" class="col btn btn-secondary btn-secondary-custom"><i class="mr-2 bi bi-pencil-square"></i>Edit Profile</button>
                            <button @click="actionPassword" class="col ml-2 btn btn-secondary btn-secondary-custom"><i class="bi bi-key-fill"></i> Change Password</button>
                        </div>
                    </div>
                </div>
                <div class="card bg-light col ml-2" style="border-radius: 1rem; width:600px;" v-if="editModal">
                    <div class="card-body ml-3 mr-3">
                        <div class="border-bottom d-flex mb-3" style="justify-content: space-between;">
                            <h4 class="text-center"><b>Edit Your Profile</b></h4>
                            <button @click="closeModal" style="background: none; border: none;"><i class="bi bi-arrows-angle-contract"></i></button>
                        </div>
                        <form @submit.prevent="editUser">
                            <div class="row form-group" v-if="user.roles_id == 0">
                                <label class="col-5">Full Name</label>
                                <input type="text" id="fullname" class="col-7 form-control" v-model="fullname" required>
                            </div>
                            <div class="row form-group">
                                <label class="col-5">Address</label>
                                <textarea rows="2" type="text" id="address" class="col-7 form-control" v-model="address" required></textarea>
                            </div>
                            <div class="row form-group">
                                <label class="col-5">City</label>
                                <input type="text" id="city" class="col-7 form-control" v-model="city" required>
                            </div>
                            <div class="row form-group">
                                <label class="col-5">Pin Code</label>
                                <input type="number" id="pincode" class="col-7 form-control" v-model="pincode" required>
                            </div>
                            <p class="text-muted">For confirming changes please enter your password!</p>
                            <div class="row form-group">
                                <label class="col-5">Password</label>
                                <input type="password" id="password" class="col-7 form-control" v-model="con_password" required>
                            </div>
                                <div><button type="submit" class='btn btn-block btn-secondary btn-secondary-custom'><i class="bi bi-pencil-square"></i> Edit</button></div>
                        </form>
                    </div>
                </div>
                <div class="card bg-light col ml-2" style="border-radius: 1rem; width:600px;" v-else-if="changePassword">
                    <div class="card-body ml-3 mr-3">
                        <div class="border-bottom d-flex mb-3" style="justify-content: space-between;">
                            <h4 class="text-center"><b>Change Password</b></h4>
                            <button @click="closeModal" style="background: none; border: none;"><i class="bi bi-arrows-angle-contract"></i></button>
                        </div>
                        <form @submit.prevent="editPassword">
                            <div class="row form-group">
                                <label class="col-5">Old Password</label>
                                <input type="password" id="old_password" class="col-7 form-control" v-model="old_password" required>
                            </div>
                            <div class="row form-group">
                                <label class="col-5">New Password</label>
                                <input type="password" id="new_password" class="col-7 form-control" v-model="new_password" required>
                            </div>
                            <div class="row form-group">
                                <label class="col-5">Confirm Password</label>
                                <input type="password" id="new2_password" class="col-7 form-control" v-model="new2_password" required>
                            </div>
                            <p class="alert alert-warning">⚠️ This action can not be undo!</p>
                            <div><button type="submit" class='btn btn-block btn-secondary btn-secondary-custom'><i class="bi bi-pencil-square"></i> Change Password</button></div>
                        </form>
                    </div>
                </div>
                <div class="col" v-else>

                </div>
            </div>

    </div>
</template>

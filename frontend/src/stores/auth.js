import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import router from '@/router'

export const authStore = defineStore('auth', ()=>{
    const token = ref(localStorage.getItem('token') || null)

    const user = ref(JSON.parse(localStorage.getItem('user')) || null)

    const userLoggedIn = computed(() => !!token.value)

    async function login(uname,password) {
        try{
            const response = await fetch('http://localhost:5000/api/login',{
                method:'POST',
                headers:{
                    'Content-Type':'application/json',
                },
                body: JSON.stringify({uname:uname, password: password}),
            })

            const data = await response.json()
            
            

            if (!response.ok){
                throw new Error(data.message || 'Fail to login!')
            }
            const accessToken = data.access_token
            token.value = accessToken
            localStorage.setItem('token', accessToken)

            if (uname=='admin'){
                await fetchUser()
                router.push('/')
            }else{
                await fetchUser()
                router.push('/')
            }
            
        }catch(e){
            console.error('Error:', e)
            throw e
        }
    }


    async function fetchUser() {
        if(!token.value) return
        try{
            const response = await fetch('http://localhost:5000/api/userinfo', {
                headers: {'Authorization':`Bearer ${token.value}`}
            })
            
            if (response.ok){
                const data = await response.json()
                user.value = data.user
                localStorage.setItem('user', JSON.stringify(data.user))
            }
        }catch(e){
            console.error('Error:', e)
            throw e
        }
    }
    async function register(uname, fname, email, password, address, ucity, pincode){
        try{
            const response = await fetch('http://localhost:5000/api/register',{
                method:'POST',
                headers:{'Content-Type':'application/json',},
                body: JSON.stringify({
                    uname:uname,
                    fname:fname,
                    email:email,
                    password:password,
                    address:address,
                    ucity:ucity,
                    pincode:pincode
                }),
            })
            const data = await response.json()

            if (!response.ok){
                throw new Error(data.message || 'Fail to register!')
            }

            router.push('/')
        }catch(e){
            console.error('Error:', e)
            throw e
        }
    }

    const isAdmin = computed(() => {
        return user.value && user.value.username === 'admin';
    })

    function logout(){
        token.value=null
        user.value=null
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        router.push('/login')
    }

    return{
        token,
        user,
        login,
        logout,
        register,
        fetchUser,
        userLoggedIn,
        isAdmin
    }
}) 
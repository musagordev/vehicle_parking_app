<script setup>
    import { ref, onMounted } from 'vue'
    import { authStore } from '@/stores/auth'
    import { useRoute } from 'vue-router'
    import ParkingLotViewComponent from '@/components/ParkingLotViewComponent.vue'

    const authUserStore = authStore()
    const router = useRoute()

    const parkingLot = ref(null)
    const isLoading = ref(true)
    const errorMessage = ref(null)
    const res_list = ref([])


    const lotId = router.params.lot_id

    const fetchReservations = async () => {
    try{
        const response = await fetch(`http://localhost:5000/api/lot_reservations/${lotId}`, {
            method:'GET',
            headers:{'Authorization':`Bearer ${authUserStore.token}`}
        })

        const data= await response.json()
        
        if(!response.ok){
            throw new Error(data.message || "There is an error!")
        }
        res_list.value = data

    }catch(e){
        errorMessage.value=e.message
    }
  }
    const viewParkingLot = async () => {
        try{
            const response = await fetch(`http://localhost:5000/api/parking_lots/${lotId}`,{
            method: 'GET',
            headers:{'Authorization':`Bearer ${authUserStore.token}`}})

            const data = await response.json()

            if(!response.ok){
            throw new Error(data.message || "There is an error!")
            }

            parkingLot.value=data
        }catch(e){
            errorMessage.value=e.message
        }finally{
            isLoading.value=false
        }
    }

    onMounted(()=>{
        viewParkingLot()
        fetchReservations()
    })

</script>

<template>
    <div class="container my-5">
        <div v-if="isLoading">Loading... <i class="bi bi-hourglass-split"></i> </div>
        <div v-else-if="errorMessage">
            <p class="alert alert-danger col align-self-center"> <i class="bi bi-exclamation-triangle-fill"></i> {{ errorMessage }} </p>
        </div>
        <ParkingLotViewComponent v-if="parkingLot" :parkingLot="parkingLot" :reservationList="res_list" @lot-updated="viewParkingLot"></ParkingLotViewComponent>
    </div>
</template>

<style scoped>
</style>
<script setup>
  import { ref, onMounted } from 'vue'
  import { authStore } from '@/stores/auth'

  const passiveLots = ref([])
  const errorMessage = ref(null)
  const successMessage = ref(null)
  const authUserStore = authStore()

  const isLoading = ref(true)

  const fetchPassiveParkingLots = async () => {
    try{
        const response = await fetch('http://localhost:5000/api/parkinglots',{
            method:'GET',
            headers:{'Authorization':`Bearer ${authUserStore.token}`}
        })

        const data = await response.json()

        if (!response.ok){
            throw new Error(data.message || "Error while fetching!")
        }

        passiveLots.value = data.filter(lot => !lot.is_active)
    }catch(e){
        errorMessage.value=e.message
    }finally{
        isLoading.value = false
    }
  }
  onMounted(()=>{
    fetchPassiveParkingLots()
  })
  
</script>

<template>
    <div class="container my-5">
        <div v-if="isLoading">Yükleniyor... <i class="bi bi-hourglass-split"></i> </div>
        <div v-else-if="errorMessage">
            <p class="alert alert-danger col align-self-center"> <i class="bi bi-exclamation-triangle-fill"></i> {{ errorMessage }} </p>
        </div>
        <div v-else-if="successMessage">
            <p class="alert alert-success col align-self-center"><i class="bi bi-check-circle-fill"></i> {{ successMessage }} </p>
        </div>
        <div id="divid" class="d-flex justify-content-center align-text-center">
            <h1> Deleted Parking Lots </h1>
        </div>
        <div v-if="passiveLots.length > 0" class="table-responsive">
            <table class="table table-bordered table-hover table-striped">
                <thead class="table-success">
                    <tr>
                        <th>ID</th>
                        <th>Prime Location Name</th>
                        <th>Address</th>
                        <th>City</th>
                        <th>Pin Code</th>
                        <th>Price</th>
                        <th>Max. No of Lots</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="lot in passiveLots">
                        <td>{{lot.parking_lot_id}}</td>
                        <td><RouterLink id="link" :to="`/view-parking-lot/${lot.parking_lot_id}`">{{lot.prime_location_name}}</RouterLink></td>     
                        <td>{{lot.address}}</td>
                        <td>{{lot.lot_city}}</td>
                        <td>{{lot.pin_code}}</td>
                        <td>{{lot.price}}</td>
                        <td>{{lot.max_num_of_spots}}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        <div v-else-if="!isLoading">
            <p class="alert alert-danger"> <b>There is no deleted parking lot!</b> </p>
        </div>
        <RouterLink to="/admin-dashboard" class="ml-2 mb-2 btn btn-secondary btn-secondary-custom"><i class="bi bi-arrow-left-circle"></i> Back to Dashboard</RouterLink>
     </div>
</template>

<style scoped>
    #link{
        text-decoration: none;
        color: inherit;
    }
    #link:hover{
        text-decoration: underline;
    }
</style>
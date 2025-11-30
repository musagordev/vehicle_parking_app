<script setup>
  import { ref, onMounted } from 'vue'
  import { authStore } from '@/stores/auth'

  const parkingLots = ref([])
  const activeLots = ref([])
  const errorMessage = ref(null)
  const successMessage = ref(null)
  const isLoading = ref(true)

  const showBookingModal = ref(false)
  const bookLot = ref(null)
  const parking_spot_id = ref(null)
  const spot_number = ref(null)
  const lot_id = ref(null)
  const user_id = ref(null)
  const vehicle_no = ref(null)
  const firstAvailableSpot = ref(null)

  const lot_price = ref(null)
  const lot_address = ref(null)
  const lot_city = ref(null)

  const searchQuery = ref('')
  const searchCategory = ref('')
  const searchAvailable = ref(false)

  const authUserStore = authStore()

  const fetchParkingLots = async () => {
    try{
        const response = await fetch('http://localhost:5000/api/parkinglots',{
            method:'GET',
            headers:{'Authorization':`Bearer ${authUserStore.token}`}
        })

        const data= await response.json()
        
        if(!response.ok){
            throw new Error(data.message || "There is an error!")
        }
        
        parkingLots.value=data
        activeLots.value = parkingLots.value.filter(lot => lot.is_active)

    }catch(e){
        errorMessage.value=e.message;
    }finally{
        isLoading.value = false
    }
  }

  const performSearch = async () => {
    isLoading.value = true
    errorMessage.value = null
    successMessage.value = null

    try{
        const params = new URLSearchParams({
            q: searchQuery.value,
            category: searchCategory.value
        })

        const response = await fetch(`http://localhost:5000/api/user_search?${params}`,{
            method: 'GET',
            headers: { 'Authorization': `Bearer ${authUserStore.token}`}
        })

        const data = await response.json()

        if(!response.ok){
            throw new Error(data.message || "There is an error!")
        }

        parkingLots.value = data.results
        if(searchAvailable.value){
            activeLots.value = parkingLots.value.filter(lot => lot.is_active && availableCount(lot) > 0)
        }else{
            activeLots.value = parkingLots.value.filter(lot => lot.is_active)
        }       
        
        successMessage.value="Successfully searched!"
    }catch(e){
        console.log(e.message)
    }finally{
        isLoading.value=false
        console.log(searchAvailable)
    }   

  }

  const removeSearchParams = async () => {
    searchQuery.value = ''
    searchCategory.value = ''
    searchAvailable.value = false
    await fetchParkingLots()
  }

  const openBookingModal = async (lot) => {
    firstAvailableSpot.value = lot.parkingspots?.find(spot => spot.is_active === true && spot.status_code === 'A')
    parking_spot_id.value = firstAvailableSpot.value.parking_spot_id
    spot_number.value = firstAvailableSpot.value.spot_number
    lot_id.value = lot.parking_lot_id
    user_id.value = authUserStore.user.id
    vehicle_no.value = ''
    bookLot.value = lot.prime_location_name

    lot_price.value = lot.price
    lot_address.value = lot.address
    lot_city.value = lot.lot_city

    showBookingModal.value=true
  }

  const closeBookingModal = () => {
    showBookingModal.value=false
    parking_spot_id.value = ''
    spot_number.value = ''
    lot_id.value = ''
    user_id.value = ''
    vehicle_no.value = ''
    bookLot.value = ''
  }

  const availableCount = (lot) => {
    return lot.parkingspots?.filter(spot => spot.is_active).filter(spot => spot.status_code=='A').length || 0
  }

  const reserveASpot = async (lotid,spotid) =>{
    try{
        const response = await fetch(`http://localhost:5000/api/reserve/${lotid}/${spotid}`,{
            method:'POST',
            headers:{
                'Content-Type':'application/json',
                'Authorization':`Bearer ${authUserStore.token}`                
            },
            body:JSON.stringify({vehicle_no:vehicle_no.value})
        })

        errorMessage.value=''
        successMessage.value=''

        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.message || "Error while increasing spot!")
        }

        successMessage.value=data.message 
        closeBookingModal()
        await fetchParkingLots()  
    }catch(e){
        errorMessage.value=e.message
    }
  }
  

  onMounted(()=>{
    fetchParkingLots()
  })
</script>

<template>
    <div class="container my-5">
        <div id="divid" class="d-flex justify-content-center align-text-center">
            <h1> Welcome to Vehicle Parking Application </h1>
        </div>
        <div v-if="isLoading">Loading... <i class="bi bi-hourglass-split"></i> </div>
        <div v-else-if="errorMessage">
            <p class="alert alert-danger col align-self-center"> <i class="bi bi-exclamation-triangle-fill"></i> {{ errorMessage }} </p>
        </div>
        <div v-else-if="successMessage">
            <p class="alert alert-success col align-self-center"><i class="bi bi-check-circle-fill"></i> {{ successMessage }} </p>
        </div>
        <div class="card p-4 bg-light shadow-sm mb-5">
            <form @submit.prevent="performSearch">
                <div class="row align-items-center">
                    <div class="col-md-3">
                        <select v-model="searchCategory" id="categoryLot" class="form-control" name="category">
                            <option value="">Choose a Category</option>
                            <option value="clot_id">Search by ID</option>
                            <option value="clot_city">Search by City</option>
                            <option value="clot_name">Search by Name</option>
                            <option value="clot_address">Search by Address</option>
                            <option value="clot_pincode">Search by Pin Code</option>
                            <option value="clot_minprice">Search by Minimum Price</option>
                            <option value="clot_maxprice">Search by Maximum Price</option>
                        </select>
                    </div>
                    <div class="col-md-4">
                        <input type="text" class="form-control form-control-lg" v-model="searchQuery" placeholder="Search..." required>
                    </div>
                    <div class="col-md-2 form-check">
                        <label>Only Available</label>
                        <input class="ml-2" type="checkbox" name="searchAvailable" v-model="searchAvailable">
                    </div>
                    <div class="col-md-2">
                        <button type="submit" class="btn btn-secondary btn-secondary-custom btn-lg w-100">
                            <i class="bi bi-search"></i> Search
                        </button>
                    </div>
                    <div class="col-md-1">
                        <button type="button" @click="removeSearchParams" class="btn btn-success btn-lg">
                            <i class="bi bi-x-circle"></i>
                        </button>
                    </div>
                </div>
            </form>
        </div>
        <div v-if="activeLots.length > 0" class="table-responsive">
            <table class="table table-bordered table-hover table-striped">
                <thead class="table-success">
                    <tr>
                        <th>ID</th>
                        <th>Prime Location Name</th>
                        <th>Address</th>
                        <th>City</th>
                        <th>Pin Code</th>
                        <th>Availabity</th>
                        <th>Price</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="lot in activeLots">
                        <td>{{lot.parking_lot_id }}</td>
                        <td>{{lot.prime_location_name }}</td>
                        <td>{{lot.address }}</td>
                        <td>{{lot.lot_city }}</td>
                        <td>{{lot.pin_code }}</td>
                        <td>{{availableCount(lot)}}</td>
                        <td>{{lot.price }}</td>
                        <td><button class="btn btn-sm" :class="availableCount(lot) > 0 ? 'btn-secondary btn-secondary-custom' : 'btn-link disabled text-danger'" @click="openBookingModal(lot)">{{ availableCount(lot) > 0 ? 'Book Now' : 'Not Available!'}}</button></td>
                    </tr>
                </tbody>
            </table>
        </div>
        <div v-if="showBookingModal" class="modal-overlay">
            <div class="modal-content bg-light">
                <div class="modal-header">
                    <h3>You are booking a reservation at <b>{{bookLot}}</b></h3>
                    <button class="close-btn" @click="closeBookingModal">×</button>
                </div>
                <div class="alert mb-4 alert-info py-2">
                    <p>The price per hour of booking is <strong> ${{ lot_price }} </strong>. </p>
                    <p>Parking location is on <strong>{{ lot_address }} , {{ lot_city }}</strong></p>
                </div>
                <form @submit.prevent="reserveASpot(lot_id,parking_spot_id)" >
                    <div class="row form-group">
                        <label class="col-5">Spot ID</label>
                        <input type="text" id="parking_spot_id" class="col-7 form-control" :value="'#'+parking_spot_id" readonly>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Spot Number</label>
                        <input type="text" id="spot_number" class="col-7 form-control" :value="'#'+spot_number" readonly>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Location ID</label>
                        <input type="text" id="lot_id" class="col-7 form-control" :value="'#'+lot_id" readonly>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">User ID</label>
                        <input type="text" id="user_id" class="col-7 form-control" :value="'#'+user_id" readonly>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Vehicle No</label>
                        <input type="text" id="vehicle_no" class="col-7 form-control" v-model="vehicle_no" required>
                    </div>
                    <div class="modal-footer">
                        <button class="btn btn-block btn-secondary btn-secondary-custom" type="submit">Book</button>
                    </div>
                </form>
            </div>
        </div>
    </div>

</template>

<style scoped>
.btn-link{
    text-decoration: none;
    cursor: default;
}
    .modal-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0, 0, 0, 0.5);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 1000;
    }
    .modal-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 20px;
    }
    .modal-content {
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        width: 100%;
        max-width: 650px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
    }
    .modal-footer {
        display: flex;
        justify-content: flex-end;
    }
</style>
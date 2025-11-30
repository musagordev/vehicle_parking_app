<script setup>
  import { ref, onMounted } from 'vue'
  import { authStore } from '@/stores/auth'
  import ParkingLotComponent from '@/components/ParkingLotComponent.vue'
  import ParkingSpotViewComponent from '@/components/ParkingSpotViewComponent.vue'

  const parkingLots = ref([])
  const activeLots = ref([])
  const errorMessage = ref(null)
  const successMessage = ref(null)
  const authUserStore = authStore()

  const openViewSpot = ref(false)
  const viewSpot = ref(null)
  const viewLot = ref(null)
  const res_list = ref([])
  const viewReservation = ref(null)
  

  const isLoading = ref(true)
  const createLot = ref(false)
  const editLot = ref(false)

  const currentLotId = ref(null)

  const lotname = ref('')
  const price = ref('')
  const address = ref('')
  const l_city = ref('')
  const p_code = ref('')
  const max_spots = ref('')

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

  const createParkingLot = async () => {
    try{
        const response = await fetch('http://localhost:5000/api/parkinglots',{
        method: 'POST',
        headers: {
            'Content-Type':'application/json',
            'Authorization':`Bearer ${authUserStore.token}`
        },
        body: JSON.stringify({lotname: lotname.value, price: price.value, address: address.value, l_city:l_city.value, p_code: p_code.value, max_spots:max_spots.value })
        })

        errorMessage.value=''
        successMessage.value=''

        const data = await response.json()

        if(!response.ok){
            throw new Error(data.message || "There is an error!")
        }

        successMessage.value=data.message

        await fetchParkingLots()

        closeModal()

    }catch(e){
        errorMessage.value=e.message
    }
  }

  const openEditModal = async (parking_lot) => {
    editLot.value = true
    currentLotId.value = parking_lot.parking_lot_id

    lotname.value = parking_lot.prime_location_name
    price.value = parking_lot.price
    address.value = parking_lot.address
    l_city.value = parking_lot.lot_city
    p_code.value = parking_lot.pin_code
    max_spots.value = parking_lot.max_num_of_spots

    createLot.value = true
  }

    const fetchReservations = async (lotid) => {
    try{
        const response = await fetch(`http://localhost:5000/api/lot_reservations/${lotid}`, {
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

  const closeModal = () => {
    createLot.value=false
    editLot.value=false
    lotname.value = ''
    price.value = ''
    address.value = ''
    l_city.value = ''
    p_code.value = ''
    max_spots.value = ''
  }

  const viewSpotDetail = async (spotAndLot) => {
    viewSpot.value = spotAndLot.spot
    viewLot.value = spotAndLot.lot
    await fetchReservations(spotAndLot.lot.parking_lot_id)
    const activeRes = res_list.value.find(res => 
        res.spot_id === spotAndLot.spot.parking_spot_id && res.leaving_timestamp === null
    )

    viewReservation.value = activeRes || null  
    openViewSpot.value = true
  }

  const editParkingLot = async () => {
    try{
        const response = await fetch(`http://localhost:5000/api/parkinglots/${currentLotId.value}`, {
        method:'PUT',
        headers:{
            'Content-Type':'application/json',
            'Authorization':`Bearer ${authUserStore.token}`
        },
        body: JSON.stringify({lotname: lotname.value, price: price.value, address: address.value, l_city:l_city.value, p_code: p_code.value, max_spots:max_spots.value })
        })

        errorMessage.value=''
        successMessage.value=''

        const data =await response.json()

        if(!response.ok){
            throw new Error(data.message || "Error while editing!")
        }

        successMessage.value=data.message    

        closeModal()
        await fetchParkingLots()  

    }catch(e){
        errorMessage.value=e.message
    }
  }

  const deleteParkingLot = async (lotid) => {
    try{
        const response = await fetch(`http://localhost:5000/api/parkinglots/${lotid}`, {
        method:'DELETE',
        headers:{
            'Content-Type':'application/json',
            'Authorization':`Bearer ${authUserStore.token}`}
        })
        errorMessage.value=''
        successMessage.value=''

        const data =await response.json()

        if(!response.ok){
            throw new Error(data.message || "Error while deleting!")
        }

        successMessage.value=data.message

        await fetchParkingLots()

        alert("Successfully deleted!")
    }catch(e){
        errorMessage.value=e.message
    }
  }

    const increaseParkingSpot = async (lotid) => {
    try{
        const response = await fetch(`http://localhost:5000/api/increase_parking_spot/${lotid}`, {
        method:'PUT',
        headers:{
            'Content-Type':'application/json',
            'Authorization':`Bearer ${authUserStore.token}`
        }
        })
        errorMessage.value=''
        successMessage.value=''

        const data =await response.json()

        if(!response.ok){
            throw new Error(data.message || "Error while increasing spot!")
        }

        successMessage.value = data.message

        await fetchParkingLots()

    }catch(e){
        errorMessage.value=e.message
    }
  }

    const decreaseParkingSpot = async (lotid) => {
    try{
        const response = await fetch(`http://localhost:5000/api/decrease_parking_spot/${lotid}`, {
        method:'PUT',
        headers:{
            'Content-Type':'application/json',
            'Authorization':`Bearer ${authUserStore.token}`
        }
        })
        errorMessage.value=''
        successMessage.value=''

        const data =await response.json()

        if(!response.ok){
            throw new Error(data.message || "Error while decreasing spot!")
        }
        successMessage.value=data.message
        
        await fetchParkingLots()

    }catch(e){
        errorMessage.value=e.message
    }
  }

  const lotSubmission = () => {
    if (editLot.value){
        editParkingLot()
    }else{
        createParkingLot()
    }
  }

  onMounted(()=>{
    fetchParkingLots()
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
            <div class="row" v-if="parkingLots.length > 0">
                    <div v-for="parkingLot in activeLots"  class="col-md-4 mb-4 d-flex">
                        <ParkingLotComponent :parkingLot="parkingLot" :clickable="true" @edit-lot="openEditModal" @view-spot="viewSpotDetail" @delete-lot="deleteParkingLot" @increase-spot="increaseParkingSpot" @decrease-spot="decreaseParkingSpot"></ParkingLotComponent>        
                    </div>
            </div>
        <div>
            <button @click="createLot = !createLot" class="btn btn-secondary btn-secondary-custom">
            {{ createLot ? 'Cancel' : '+ Add a New Parking Lot' }}
            </button>
            <div v-if="createLot" class="modal-overlay">
                <div class="modal-content bg-light">
                    <div class="modal-header">
                        <h3>{{ editLot ? 'Edit Parking Lot' : 'Create a New Parking Lot'}}</h3>
                        <button class="close-btn" @click="closeModal">×</button>
                    </div>
                    <form id="create-lot-form" @submit.prevent="lotSubmission">
                        <div class="row form-group">
                            <label class="col-5">Parking Lot Name</label>
                            <input type="text" id="lotname" class="col-7 form-control" v-model="lotname" required>
                        </div>
                        <div class="row form-group">
                            <label class="col-5">Price</label>
                            <input type="number" id="price" class="col-7 form-control" v-model="price" required>
                        </div>
                        <div class="row form-group">
                            <label class="col-5">Address</label>
                            <textarea rows="2" type="text" size="text" id="address" class="col-7 form-control" v-model="address" required></textarea>
                        </div>
                        <div class="row form-group">
                            <label class="col-5">City</label>
                            <input type="text" id="l_city" class="col-7 form-control" v-model="l_city" required>
                        </div>
                        <div class="row form-group">
                            <label class="col-5">Pin Code</label>
                            <input type="number" id="p_code" class="col-7 form-control" v-model="p_code" required>
                        </div>
                        <div class="row form-group">
                            <label class="col-5">Maximum Number Of Spots</label>
                            <input type="number" id="max_spots" class="col-7 form-control" v-model="max_spots" required>
                        </div>                    
                        <div form="create-lot-form" class="modal-footer">
                            <button class="btn btn-block btn-secondary btn-secondary-custom" type="submit">{{editLot ? 'Edit' : 'Create'}}</button>
                        </div>
                    </form>
                </div>
            </div>
            <div v-if="openViewSpot" class="modal-overlay">
                <ParkingSpotViewComponent :parkingSpot="viewSpot" :parkingLot="viewLot" :reservation="viewReservation" @closeViewSpot="openViewSpot=false"></ParkingSpotViewComponent>
            </div>
        </div>
        
    </div>

</template>

<style>
.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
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

button{
    border-radius: 5px;
    cursor: pointer;
}
.form-group label{
    font-weight: bold
}
</style>
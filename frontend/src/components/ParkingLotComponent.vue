<script setup>
    import {computed} from 'vue'

    const props = defineProps({parkingLot:Object, clickable:{type: Boolean, default: false}})

    const emit = defineEmits(['edit-lot', 'delete-lot','increase-spot', 'decrease-spot', 'view-spot'])

    const occupiedCount = computed(() => {
        return props.parkingLot.parkingspots?.filter(spot => spot.is_active).filter(spot => spot.status_code=='O').length || 0
    })

    const availableCount = computed(() => {
        return props.parkingLot.parkingspots?.filter(spot => spot.is_active).filter(spot => spot.status_code=='A').length || 0
    })

    const totalCount = computed(() => occupiedCount.value + availableCount.value)
</script>

<template>
        <div class="card col bg-light">
            <div class="card-body border-bottom">
                <h4 class="text-center card-title">
                    <RouterLink id="link" v-if="clickable" :to="`/view-parking-lot/${parkingLot.parking_lot_id}`"><b>#{{parkingLot.parking_lot_id}} {{parkingLot.prime_location_name}}</b></RouterLink>       
                    <b v-else>#{{parkingLot.parking_lot_id}} {{parkingLot.prime_location_name}}</b>
                </h4>
                <div class="justify-content-center " style="text-align:center;">
                    <button class="btn btn-info btn-sm btn-secondary-custom mr-1" @click="emit('edit-lot', parkingLot)"><i class="bi bi-pencil-square"></i> Edit</button>
                    <button id="del" class="btn btn-sm btn-secondary-custom" @click="emit('delete-lot', parkingLot.parking_lot_id)">Delete <i class="bi bi-trash3"></i></button>
                </div>
                <p class="justify-content-center border-bottom mb-2 mt-2" style="text-align:center;">(Occupied {{occupiedCount}}/{{totalCount}})</p>
                <div class="d-flex justify-content-center flex-wrap">
                    <div v-for="parkingSpot in parkingLot.parkingspots">
                        <div id="spotlink" class="card text-center mt-1 mr-1 text-light" v-if="parkingSpot.is_active" @click="emit('view-spot', { spot: parkingSpot, lot: parkingLot })">
                            <div id="spot" class="card-body p-2 text-light bg-success" v-if="parkingSpot.status_code=='A'" >
                                <p class="text-light">A</p>
                            </div>
                            <div id="spot" class="card-body p-2 text-light bg-danger" v-else-if="parkingSpot.status_code=='O'">
                                <p class="text-light">O</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="d-flex mt-3 mb-3">
                <p>Change Number of Spots: </p>
                <button class="justify-content-center ml-1 mr-1 btn btn-secondary btn-secondary-custom" @click="emit('increase-spot', parkingLot.parking_lot_id)"><i class="bi bi-plus"></i></button>
                <button class="justify-content-center btn btn-secondary btn-secondary-custom" @click="emit('decrease-spot', parkingLot.parking_lot_id)"><i class="bi bi-dash"></i></button>
            </div>
        </div>
        

</template>

<style scoped>
    .card{
        border-radius:0.75rem; 
        display:flex;
    }
    #del{
        color: #ffffff; 
        background-color: #ff4a02ff; 
        border-color: #ff5202ff;
    }
    #spot{
        line-height:1;
        height:35px;
        text-align: center;
        width:45px;
        border-radius:0.75rem;
    }
    #spotlink{
        cursor: pointer;
    }
    #spotlink:hover{
        transform: scale(1.1); 
    }
    #link{
        text-decoration: none;
        color: inherit;
    }
    #link:hover{
        color: #3eeff8;
    }
    
</style>
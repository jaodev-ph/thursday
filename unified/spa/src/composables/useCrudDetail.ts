import { ref, computed, watch, onMounted, type Ref, type ComputedRef } from 'vue'
import { useRoute } from 'vue-router'
import api from "@/plugins/axios";
interface crudDetailProps<T> {
  moduleName: string
}

export default function useCrudDetail<T>(
  props: crudDetailProps<T>,
) {
  console.log('props', props)
  const fields = ref<any>({});
  const route = useRoute()
  console.log('route detail page', route.params._id)

  const routeId = computed(() => route.params._id as string ?? null)
  console.log('routeId', routeId.value)
  const onLoad = async () => {  
    console.log(' crud detials onload', route.params._id);
    try {
      const id = routeId.value || 'references';
      const response = await api.get(`/${props.moduleName}/${id}`)
      const result = response.data;
      console.log('result', result)
      fields.value = result.record as T;
      console.log('fields_jao_detail', fields.value)
    } catch (error) {
      console.error('error', error)
    }
  };
  watch(routeId, (newId) => {
    console.log('newId', newId)
    onLoad();
  })

  return {
    fields,
    onLoad,
  };
}
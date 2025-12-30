import { useEffect, useRef } from 'react'
import { useFilters } from '../context/FilterContext'

/**
 * Custom hook to handle filtered data loading
 * Prevents infinite loops by only reloading when filters actually change
 */
export function useFilteredData(loadDataFunction, dependencies = []) {
  const { filters } = useFilters()
  const filtersRef = useRef(null)
  const isInitialMount = useRef(true)

  useEffect(() => {
    const currentFilters = JSON.stringify(filters)
    
    // On initial mount, always load data
    if (isInitialMount.current) {
      isInitialMount.current = false
      filtersRef.current = currentFilters
      loadDataFunction()
      return
    }

    // On subsequent renders, only reload if filters actually changed
    if (filtersRef.current !== currentFilters) {
      filtersRef.current = currentFilters
      loadDataFunction()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filters, ...dependencies])
}


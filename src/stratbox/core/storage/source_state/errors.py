"""Source-state quota failures retain the rejecting dimension and projection."""
from stratbox.shared.errors import StratboxValueError


class SourceStateCapacityExceeded(StratboxValueError):
    def __init__(self, dimension, *, current, required, limit):
        self.dimension,self.current,self.required,self.limit = dimension,current,required,limit
        self.projected = current+required
        super().__init__('source_state.capacity_exhausted',context={
            'dimension':dimension,'current':current,'required':required,
            'projected':self.projected,'limit':limit})

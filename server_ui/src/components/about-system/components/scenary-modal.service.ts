import { inject, Injectable } from "@angular/core";
import { NonNullableFormBuilder, Validators } from "@angular/forms";
import { NzModalService } from "ng-zorro-antd/modal";
import { Observable } from "rxjs";
import { ScenaryModalComponent } from "./scenary-modal.component";
import { UniversalFormModalComponent } from "../../universal-form-modal/universal-form-modal.component";



@Injectable({ providedIn: 'root' })
export class ScenaryModalService {
    private readonly modal = inject(NzModalService);
    private readonly fb = inject(NonNullableFormBuilder);

    openEditModal(data?: any, requiredData?: any): Observable<any | undefined> {
        const form = this.fb.group({
            id: [null, []],
            system_id: [requiredData.system_id, [Validators.required]],
            name: ['', [Validators.required]],
            description: [null, []],
        });
// class ScenarioModel(BaseListConfigModel):
//     name: str
//     system_id: UUID
//     description: str | None = None
//     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
//     updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
//     is_active: bool = False
//     steps: list[UUID] = []
        if (data) {
            form.patchValue(data);
        }

        const modalRef = this.modal.create({
            nzTitle: data ? 'Редактирование' : 'Создание',
            nzContent: UniversalFormModalComponent,
            nzFooter: null,
            nzData: {
                form,
                component: ScenaryModalComponent 
            }
        });

        return modalRef.afterClose;
    }
}

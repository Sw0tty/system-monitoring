import { inject, Injectable, signal } from "@angular/core";
import { NonNullableFormBuilder, Validators } from "@angular/forms";
import { NzModalService } from "ng-zorro-antd/modal";
import { Observable, take } from "rxjs";
import { ScenarioModalComponent } from "./scenario-modal.component";
import { UniversalFormModalComponent } from "../../universal-form-modal/universal-form-modal.component";
import { Flow } from "../../../types/flow.type";


@Injectable({ providedIn: 'root' })
export class ScenarioModalService {
    private readonly modal = inject(NzModalService);
    private readonly fb = inject(NonNullableFormBuilder);

    openEditModal(data?: any, requiredData?: any): Observable<any | undefined> {
        const form = this.fb.group({
            id: [null, []],
            system_id: [requiredData.system_id, [Validators.required]],
            name: ['', [Validators.required]],
            description: [null, []],
            flow: [{ nodes: [], edges: [] } as Flow, []],
        });

        if (data) {
            form.patchValue(data);
        }

        const isModalReady = signal<boolean>(false);
        const modalRef = this.modal.create({
            nzTitle: data ? 'Редактирование' : 'Создание',
            nzContent: UniversalFormModalComponent,
            nzFooter: null,
            nzWrapClassName: 'wide-modal',
            nzCentered: true,
            nzData: {
                form,
                component: ScenarioModalComponent,
                isModalReady
            }
        });

        modalRef.afterOpen.pipe(take(1)).subscribe(() => {
            isModalReady.set(true);
        });

        return modalRef.afterClose;
    }
}

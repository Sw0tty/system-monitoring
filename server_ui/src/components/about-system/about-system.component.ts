import { filter } from "rxjs";
import { Component, inject, input, OnInit, signal } from "@angular/core";
import { SHARED_UI } from "../../app/shared-ui";
import { WebSystemsService } from "../../services/systems.service";
import { IAction } from "../app-content-layout/app-content-layout.component";
import { ScenarioModalService } from "./components/scenario-modal.service";
import { UUID } from "../../types/uuid.type";
import { WebSystem } from "../../types/web-system.type";
import { AppFlowComponent } from "../app-flow/app-flow.component";
import { ScenariosService } from "../../services/scenarios.service";


@Component({
    selector: 'about-system',
    templateUrl: './about-system.component.html',
    styleUrl: './about-system.component.scss',
    imports: [
        SHARED_UI,
        AppFlowComponent,
    ],
})
export class AboutSystemComponent implements OnInit {
    
    public id = input.required<UUID>();
    protected isLoading = signal<boolean>(false);
    private systemService = inject(WebSystemsService);
    private scenarioService = inject(ScenariosService);
    private scenarioModalService = inject(ScenarioModalService);
    protected systemData: WebSystem | undefined = undefined;

    readonly headerActions: IAction[] = [
        {
            id: 1,
            title: "+ Add scenario",
            func: () => this.openScenarioModal()
        }
    ];

    public async ngOnInit(): Promise<void> {
        console.log(this.id());
        await this.loadSystemData();
    }

    public async loadSystemData() {
        this.isLoading.set(true);
        this.systemData = await this.systemService.loadItemById(this.id());
        this.isLoading.set(false);
    }

    openScenarioModal(): void {
        this.scenarioModalService.openEditModal(undefined, { system_id: this.systemData!.id })
        .pipe(
            filter(result => !!result)
        )
        .subscribe(formData => {
            console.log(formData)
            this.scenarioService.addItem(formData).then(() => {
                this.loadSystemData()
            });
        });
    }

}